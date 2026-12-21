# Skill mechanics

## Invocation and dependencies

- **Model-invoked**: the description is written for the model and spells out the distinct trigger branches; shared disciplines can be loaded by the user or by an authorized workflow.
- **User-invoked**: Pi's `disable-model-invocation: true` stays in sync with `policy.allow_implicit_invocation: false` in Codex's `agents/openai.yaml`. The user is the entry point; when another skill lacks its preconditions, prompt the user to invoke it explicitly rather than starting it on your own.
- A Ralph worker is already authorized to implement a Ticket and may load `implement-lqy-en`, tdd, and review. Do not mechanically apply upstream's user-only classification to this authorization chain.
- After the user explicitly runs `chief-of-staff-lqy-en`, its authorized tasks may call retro, spec, tickets, and the subagent implementation entry point as that skill's process describes; the final retro step follows the substitution rule chief spells out. This is an authorized invocation chain and does not change the explicit invocation metadata of each entry point.

When another discipline needs to be executed, say explicitly "read and execute the SKILL.md of `<name>`", locating it by its actual path in the current skills list; do not assume a Claude `Skill` tool exists, and do not treat a bare `/name` as already loaded.

Relative supporting-file paths resolve from the skill directory; project data paths resolve from the task workspace. The installed version must be self-contained and cannot depend on this repository's mirror or baseline.

## Splitting

Extract a model-invoked skill only for an independently triggered concept or real reuse; it permanently adds description cost. A router only recommends entry points to a human and cannot automatically start a user-only workflow.

See [SKILL.md](SKILL.md) for when to split by sequence. Do not add a dispatcher, registry, or multi-agent platform for the sake of invocation form.
