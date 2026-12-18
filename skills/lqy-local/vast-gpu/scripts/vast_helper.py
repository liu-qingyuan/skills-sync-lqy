#!/usr/bin/env python3
"""Compact Vast.ai helpers on top of the official `vastai` CLI.

  check                                    CLI, API key, credit, instances, ssh key, proxy
  save-key                                 move an API key from the clipboard to the key file
  market  --min-vram GB --disk GB          per-GPU-model value table (DLPerf per $/h)
  offers  --model NAME --disk GB [--top N] best single offers of one model
          [--volume] [--machine ID]        only machines selling volumes / only one machine
  create  OFFER_ID --disk GB --label NAME  register the ssh key if needed, rent the offer
          [--volume-offer ID --volume-size GB | --link-volume ID] [--mount PATH]
  wait    ID [--timeout S]                 poll until running, then verify over ssh
  list                                     your instances, one line each, plus credit
  stop    ID                               stop one instance (disk still billed)
  destroy ID                               destroy one instance and confirm it is gone
  volumes                                  your volumes, one line each
  delete-volume ID                         delete one unattached volume and confirm it is gone

Every row prints one line; the CLI's JSON and the API key never reach the caller.
Without https_proxy in the environment, the macOS system proxy is used.
"""

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

BLACKWELL = ("RTX 50", "RTX PRO 6000", "B200", "B100", "GB200")  # need CUDA >= 12.8
KEY_FILE = Path.home() / ".config/vastai/vast_api_key"
PUBKEY = Path.home() / ".ssh/id_ed25519.pub"
IMAGE = "vastai/pytorch:@vastai-automatic-tag"
REMOTE_CHECK = ('nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader; df -h / | tail -1; '
                'free -g | sed -n 2p; python3 --version; for u in https://huggingface.co https://github.com; '
                'do curl -s -m 10 -o /dev/null -w "$u %{http_code}\\n" $u; done')


def use_system_proxy():
    if os.environ.get("https_proxy") or shutil.which("scutil") is None:
        return None
    conf = dict(re.findall(r"(\w+) : (\S+)", subprocess.run(["scutil", "--proxy"], capture_output=True, text=True).stdout))
    if conf.get("HTTPSEnable") != "1":
        return None
    url = f"http://{conf['HTTPSProxy']}:{conf['HTTPSPort']}"
    os.environ["https_proxy"] = os.environ["http_proxy"] = url
    return url


# Some proxies drop TLS to console.vast.ai (the CLI default) but pass cloud.vast.ai,
# which serves the same API. After one network failure, VAST_URL switches every later
# vastai call (including ones the CLI makes internally) to it.
FALLBACK_URL = "https://cloud.vast.ai"
NETWORK_ERRORS = ("SSLError", "ConnectionError", "ConnectTimeout", "ReadTimeout")


def run(cmd, timeout=90):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        out = None
    failed = out is None or out.returncode
    detail = "" if out is None else (out.stderr.strip() or out.stdout.strip())
    network = out is None or any(e in detail for e in NETWORK_ERRORS)
    if failed and network and cmd[0] == "vastai" and os.environ.get("VAST_URL") != FALLBACK_URL:
        os.environ["VAST_URL"] = FALLBACK_URL
        print(f"vast API unreachable; retrying via {FALLBACK_URL}", file=sys.stderr)
        return run(cmd, timeout)
    if out is None:
        sys.exit(f"{' '.join(cmd[:3])} timed out after {timeout}s: check the network or proxy")
    if failed:
        sys.exit(f"{' '.join(cmd[:3])} failed: {detail[-500:]}")
    return out.stdout


def vast(*args):
    return json.loads(run(["vastai", *args, "--raw"]))


def check(args):
    proxy = use_system_proxy() or os.environ.get("https_proxy")
    if shutil.which("vastai") is None:
        sys.exit("vastai missing: run `uv tool install vastai`")
    print(f"vastai {run(['vastai', '--version']).strip()}; proxy {proxy or 'none'}")
    if not KEY_FILE.exists():
        sys.exit(f"api key missing: {KEY_FILE}; create one in the browser, then run save-key")
    print(f"api key ok; credit ${vast('show', 'user').get('credit', 0):.2f}")
    print(f"instances {len(vast('show', 'instances'))} (see list)")
    body = PUBKEY.read_text().split()[1] if PUBKEY.exists() else None
    registered = body and any(body in (k.get("public_key") or "") for k in vast("show", "ssh-keys"))
    print(f"ssh key {'registered' if registered else 'not registered; create adds it' if body else f'missing: {PUBKEY}'}")


def save_key(args):
    key = subprocess.run(["pbpaste"], capture_output=True, text=True).stdout.strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]{32,}", key):
        sys.exit("clipboard does not hold an API key: copy it again, or ask the user to paste it into " + str(KEY_FILE))
    KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(KEY_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(key)
    subprocess.run(["pbcopy"], input="", text=True)
    print(f"saved to {KEY_FILE}; clipboard cleared")
    print(f"api key ok; credit ${vast('show', 'user').get('credit', 0):.2f}")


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


def volume_offers(machines, size=1):
    """Cheapest volume offer per machine: {machine_id: offer}. An unfiltered search
    returns only a partial list (~90 rows), so always ask for specific machines."""
    best = {}
    ids = ",".join(str(m) for m in set(machines))
    for v in vast("search", "volumes", f"machine_id in [{ids}] disk_space>={size}", "--limit", "1000") if ids else []:
        if v["machine_id"] not in best or v["storage_cost"] < best[v["machine_id"]]["storage_cost"]:
            best[v["machine_id"]] = v
    return best


def offers(args):
    if args.machine:  # re-renting next to a volume: the volume's machine is the only choice
        rows = search(f"machine_id={args.machine}", args.disk)
    elif args.model:
        rows = search(base_query(args) + f" gpu_name={args.model.replace(' ', '_')}", args.disk)
    else:
        sys.exit("give --model, or --machine for a volume's machine")
    vols = volume_offers(o["machine_id"] for o in rows) if args.volume else {}
    if args.volume:
        rows = [o for o in rows if o["machine_id"] in vols]
    print(f"{'offer_id':>10} {'$/h':>6} {'DLP/$':>6} {'rel':>5} {'inet':>5} {'disk':>5} {'ram':>4} {'cuda':>5} {'days':>5} "
          f"{'machine':>7} {' vol_offer vol$/GBmo ' if args.volume else ''}country")
    for o in rows[: args.top]:
        days = (o.get("duration") or 0) / 86400
        v = vols.get(o["machine_id"])
        vol = f"{v['id']:>10} {v['storage_cost']:9.2f} " if v else ""
        print(f"{o['id']:>10} {o['dph_total']:6.3f} {o['dlperf_per_dphtotal']:6.0f} {o['reliability']:5.3f} "
              f"{o['inet_down']:5.0f} {o['disk_space']:5.0f} {o['cpu_ram'] / 1024:3.0f}G {o.get('cuda_max_good') or 0:5.1f} "
              f"{days:5.0f} {o['machine_id']:>7} {vol}{o.get('geolocation')}")


def create(args):
    if not PUBKEY.exists():
        sys.exit(f"missing {PUBKEY}: create an ed25519 key first")
    pub = PUBKEY.read_text().strip()
    if not any(pub.split()[1] in (k.get("public_key") or "") for k in vast("show", "ssh-keys")):
        run(["vastai", "create", "ssh-key", pub])
        print("registered local ssh key")
    extra = []
    if args.volume_offer:  # must be on the GPU offer's machine: take both from one `offers --volume` row
        extra = ["--create-volume", str(args.volume_offer), "--volume-size", str(args.volume_size),
                 "--volume-label", args.label, "--mount-path", args.mount]
    elif args.link_volume:
        extra = ["--link-volume", str(args.link_volume), "--mount-path", args.mount]
    r = vast("create", "instance", str(args.offer_id), "--image", args.image, "--disk", str(args.disk),
             "--ssh", "--direct", "--cancel-unavail", "--label", args.label, *extra)
    print(f"created instance {r['new_contract']}; billing has started")
    if extra:
        print(f"volume mounted at {args.mount}; see `volumes`")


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
    ssh = ["ssh", "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=15", "-p", str(port), f"root@{host}"]
    print(f"running {i['gpu_name']} ${i['dph_total']:.3f}/h {i.get('geolocation')}")
    print(" ".join(ssh[5:]))
    for _ in range(6):  # sshd may lag behind the running status
        out = subprocess.run([*ssh, REMOTE_CHECK], capture_output=True, text=True, timeout=120)
        if out.returncode == 0:
            print(out.stdout.strip())
            return
        time.sleep(10)
    sys.exit(f"ssh check failed: {out.stderr.strip()[-300:]}")


def list_instances(args):
    rows = vast("show", "instances")
    for i in rows:
        hours = (time.time() - (i.get("start_date") or time.time())) / 3600
        print(f"{i['id']:>10} {i.get('gpu_name')} {i.get('actual_status')} ${i.get('dph_total') or 0:.3f}/h "
              f"{hours:.1f}h {i.get('geolocation')} label={i.get('label')}")
    if not rows:
        print("no instances")
    print(f"credit ${vast('show', 'user').get('credit', 0):.2f}")


def stop(args):
    run(["vastai", "stop", "instance", str(args.id)])
    print(f"stopped {args.id}; GPU billing paused, disk still billed")


def destroy(args):
    ids = {i["id"]: i for i in vast("show", "instances")}
    if args.id not in ids:
        sys.exit(f"instance {args.id} not found among your instances: {sorted(ids) or 'none'}")
    i = ids[args.id]
    print(f"destroying {args.id} {i.get('gpu_name')} ${i.get('dph_total') or 0:.3f}/h {i.get('geolocation')}")
    run(["vastai", "destroy", "instance", str(args.id), "-y"])
    for _ in range(12):
        if args.id not in {r["id"] for r in vast("show", "instances")}:
            print(f"destroyed {args.id}; credit ${vast('show', 'user').get('credit', 0):.2f}")
            return
        time.sleep(5)
    sys.exit(f"instance {args.id} still listed after destroy: check the console")


# `vastai show volumes` requests /volumes without a trailing slash; the 301 points at
# console.vast.ai, which some proxies break. Ask cloud.vast.ai for /volumes/ directly.
def show_volumes():
    req = urllib.request.Request(f"{FALLBACK_URL}/api/v0/volumes/?owner=me&type=all_volume",
                                 headers={"Authorization": f"Bearer {KEY_FILE.read_text().strip()}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["volumes"]


def list_volumes(args):
    rows = show_volumes()
    for v in rows:
        print(f"{v['id']:>10} {v.get('label')} {v.get('status')} {v['disk_space']:.0f}GB "
              f"${v.get('storage_total_cost') or 0:.5f}/h machine={v['machine_id']} {v.get('geolocation')} "
              f"instances={v.get('instances') or []}")
    if not rows:
        print("no volumes")


def delete_volume(args):
    ids = {v["id"]: v for v in show_volumes()}
    if args.id not in ids:
        sys.exit(f"volume {args.id} not found among your volumes: {sorted(ids) or 'none'}")
    if ids[args.id].get("instances"):
        sys.exit(f"volume {args.id} is attached to {ids[args.id]['instances']}: destroy those instances first")
    run(["vastai", "delete", "volume", str(args.id)])
    if args.id in {v["id"] for v in show_volumes()}:
        sys.exit(f"volume {args.id} still listed after delete: check the console")
    print(f"deleted volume {args.id}; its data is gone")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("save-key")
    for name in ("market", "offers"):
        s = sub.add_parser(name)
        s.add_argument("--min-vram", type=float, default=24, help="GB")
        s.add_argument("--disk", type=int, default=100, help="GB to allocate; also prices storage")
        s.add_argument("--min-reliability", type=float, default=0.98)
        s.add_argument("--min-inet", type=int, default=300, help="Mbps download")
        s.add_argument("--no-cn", action="store_true", help="exclude China hosts (HF/GitHub need mirrors there)")
        s.add_argument("--top", type=int, default=12 if name == "market" else 6)
        if name == "offers":
            s.add_argument("--model", help='exact gpu_name, e.g. "RTX 5090"')
            s.add_argument("--volume", action="store_true", help="only machines that sell volumes")
            s.add_argument("--machine", type=int, help="only this machine (where a volume lives)")
    s = sub.add_parser("create")
    s.add_argument("offer_id", type=int)
    s.add_argument("--disk", type=int, required=True, help="GB")
    s.add_argument("--label", required=True, help="project name")
    s.add_argument("--image", default=IMAGE)
    v = s.add_mutually_exclusive_group()
    v.add_argument("--volume-offer", type=int, help="vol_offer from the same `offers --volume` row")
    v.add_argument("--link-volume", type=int, help="existing volume ID (same machine only)")
    s.add_argument("--volume-size", type=int, default=10, help="GB of the new volume; fixed after creation")
    s.add_argument("--mount", default="/data", help="volume mount path")
    s = sub.add_parser("wait")
    s.add_argument("id", type=int)
    s.add_argument("--timeout", type=int, default=600, help="seconds")
    sub.add_parser("list")
    sub.add_parser("volumes")
    for name in ("stop", "destroy", "delete-volume"):
        sub.add_parser(name).add_argument("id", type=int)
    args = p.parse_args()
    if args.cmd != "check":
        use_system_proxy()
    {"check": check, "save-key": save_key, "market": market, "offers": offers, "create": create, "wait": wait,
     "list": list_instances, "stop": stop, "destroy": destroy, "volumes": list_volumes,
     "delete-volume": delete_volume}[args.cmd](args)


if __name__ == "__main__":
    main()
