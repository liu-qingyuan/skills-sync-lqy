#!/usr/bin/env python3
"""Compact Vast.ai helpers on top of the official `vastai` CLI.

  market  --min-vram GB --disk GB         per-GPU-model value table (DLPerf per $/h)
  offers  --model NAME --disk GB [--top N] best single offers of one model
  wait    ID [--timeout S]                 poll until running, print the ssh command
  list                                     your instances, one line each, plus credit
  destroy ID                               destroy one instance and confirm it is gone

Every row prints one line; the CLI's JSON never reaches the caller.
"""

import argparse
import json
import statistics
import subprocess
import sys
import time

BLACKWELL = ("RTX 50", "RTX PRO 6000", "B200", "B100", "GB200")  # need CUDA >= 12.8


def vast(*args):
    out = subprocess.run(["vastai", *args, "--raw"], capture_output=True, text=True)
    if out.returncode:
        sys.exit(f"vastai {' '.join(args)} failed: {out.stderr.strip() or out.stdout.strip()}")
    return json.loads(out.stdout)


def search(query, disk, limit=400):
    rows = vast("search", "offers", query, "-o", "dlperf_per_dphtotal-", "--storage", str(disk), "--limit", str(limit))
    # Blackwell cards are useless with an older driver; region is left to the caller.
    return [o for o in rows if not o["gpu_name"].startswith(BLACKWELL) or (o.get("cuda_max_good") or 0) >= 12.8]


def base_query(args):
    q = f"num_gpus=1 reliability>{args.min_reliability} gpu_ram>={args.min_vram} disk_space>={args.disk} inet_down>={args.min_inet} direct_port_count>=1"
    if args.no_cn:
        q += " geolocation notin [CN]"
    return q


def market(args):
    groups = {}
    for o in search(base_query(args), args.disk):
        groups.setdefault(o["gpu_name"], []).append(o)
    rows = []
    for name, offers in groups.items():
        prices = sorted(o["dph_total"] for o in offers)
        rows.append((
            statistics.median(o["dlperf_per_dphtotal"] for o in offers), name, len(offers),
            prices[len(prices) // 10], statistics.median(prices), offers[0]["gpu_ram"] / 1024,
        ))
    print(f"{'gpu':16} {'n':>4} {'p10$/h':>7} {'med$/h':>7} {'medDLP/$':>9} {'vram':>5}")
    for dlp, name, n, p10, med, vram in sorted(rows, reverse=True)[: args.top]:
        print(f"{name:16} {n:4d} {p10:7.3f} {med:7.3f} {dlp:9.0f} {vram:4.0f}G")


def offers(args):
    rows = search(base_query(args) + f" gpu_name={args.model.replace(' ', '_')}", args.disk)
    print(f"{'offer_id':>10} {'$/h':>6} {'DLP/$':>6} {'rel':>5} {'inet':>5} {'disk':>5} {'ram':>4} {'cuda':>5} {'days':>5}  country")
    for o in rows[: args.top]:
        days = (o.get("duration") or 0) / 86400
        print(f"{o['id']:>10} {o['dph_total']:6.3f} {o['dlperf_per_dphtotal']:6.0f} {o['reliability']:5.3f} "
              f"{o['inet_down']:5.0f} {o['disk_space']:5.0f} {o['cpu_ram'] / 1024:3.0f}G {o.get('cuda_max_good') or 0:5.1f} "
              f"{days:5.0f}  {o.get('geolocation')}")


def wait(args):
    deadline = time.time() + args.timeout
    while True:
        i = vast("show", "instance", str(args.id))
        status = i.get("actual_status")
        if status == "running":
            break
        if status in ("exited", "offline", "unknown") or time.time() > deadline:
            sys.exit(f"instance {args.id} is {status!r}: destroy it and rent another offer")
        time.sleep(10)
    direct = (i.get("ports") or {}).get("22/tcp")
    host, port = (i["public_ipaddr"], direct[0]["HostPort"]) if direct else (i["ssh_host"], i["ssh_port"])
    print(f"running {i['gpu_name']} ${i['dph_total']:.3f}/h {i.get('geolocation')}")
    print(f"ssh -p {port} root@{host}")


def list_instances(args):
    rows = vast("show", "instances")
    for i in rows:
        hours = (time.time() - (i.get("start_date") or time.time())) / 3600
        print(f"{i['id']:>10} {i.get('gpu_name')} {i.get('actual_status')} ${i.get('dph_total') or 0:.3f}/h "
              f"{hours:.1f}h {i.get('geolocation')} label={i.get('label')}")
    if not rows:
        print("no instances")
    print(f"credit ${vast('show', 'user').get('credit', 0):.2f}")


def destroy(args):
    ids = {i["id"]: i for i in vast("show", "instances")}
    if args.id not in ids:
        sys.exit(f"instance {args.id} not found among your instances: {sorted(ids) or 'none'}")
    i = ids[args.id]
    print(f"destroying {args.id} {i.get('gpu_name')} ${i.get('dph_total') or 0:.3f}/h {i.get('geolocation')}")
    out = subprocess.run(["vastai", "destroy", "instance", str(args.id), "-y"], capture_output=True, text=True)
    if out.returncode:
        sys.exit(f"vastai destroy failed: {out.stderr.strip() or out.stdout.strip()}")
    for _ in range(12):
        if args.id not in {r["id"] for r in vast("show", "instances")}:
            print(f"destroyed {args.id}; credit ${vast('show', 'user').get('credit', 0):.2f}")
            return
        time.sleep(5)
    sys.exit(f"instance {args.id} still listed after destroy: check the console")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("market", "offers"):
        s = sub.add_parser(name)
        s.add_argument("--min-vram", type=float, default=24, help="GB")
        s.add_argument("--disk", type=int, default=100, help="GB to allocate; also prices storage")
        s.add_argument("--min-reliability", type=float, default=0.98)
        s.add_argument("--min-inet", type=int, default=300, help="Mbps download")
        s.add_argument("--no-cn", action="store_true", help="exclude China hosts (HF/GitHub need mirrors there)")
        s.add_argument("--top", type=int, default=12 if name == "market" else 6)
        if name == "offers":
            s.add_argument("--model", required=True, help='exact gpu_name, e.g. "RTX 5090"')
    s = sub.add_parser("wait")
    s.add_argument("id", type=int)
    s.add_argument("--timeout", type=int, default=600, help="seconds")
    sub.add_parser("list")
    s = sub.add_parser("destroy")
    s.add_argument("id", type=int)
    args = p.parse_args()
    {"market": market, "offers": offers, "wait": wait, "list": list_instances, "destroy": destroy}[args.cmd](args)


if __name__ == "__main__":
    main()
