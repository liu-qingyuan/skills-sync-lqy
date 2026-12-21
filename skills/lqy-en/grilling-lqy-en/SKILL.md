---
name: grilling-lqy-en
description: "Relentlessly question the user about a plan, decision or idea. Use when the user wants to stress-test their thinking, or uses a grill-related trigger word."
---

Keep questioning the user until you reach a shared understanding. Map the thinking as a **design decision tree**: each decision branches into the follow-up decisions that depend on it.

The first version runs the confirmed core path end to end, using the simplest workable approach; it does not aim for a complete system. The decision tree covers only the current goal and the decisions necessary to the approach or acceptance; do not expand the scope to exhaust potential risks.

New security, authentication, access control, review, audit, guardrail or defensive validation requirements are included only when the user explicitly raises them or confirms them when asked; unconfirmed, they are not added by default. You may ask when the relevant trade-off comes up; if one is genuinely a necessary condition for the current goal, state the concrete evidence and minimal approach at the earliest relevant discussion; if it is discovered only later, go straight back to discussion - do not add it on your own and do not silently omit it. Do not declare something "required" on general best practice alone, and do not turn it into a checklist asked every time.

Proceed in **rounds**. The **frontier** is every question whose prerequisite decisions are all settled: it can be asked now without guessing at answers not yet heard. By default, ask the whole frontier in one round: number each question and give a recommended answer, then wait for the user's answers before moving to the next round. When the user explicitly asks for one question at a time, follow their pace.

Format each round like this:

```
❓ **Q1** - **<question title>**: <question body; may be several paragraphs and may include several options>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body; may be several paragraphs and may include several options>

➡️ <your recommended answer>
```

Phrase questions so that "yes" means accepting your recommended answer.

Each round of answers changes the design decision tree: settled decisions push the frontier outward, unlocking the questions that depend on them. Recompute the frontier and ask the next round. If a question's answer depends on another question not yet answered in the same round, it belongs in the *next* round, not this one.

Finding *facts* is your job, never the user's. If a frontier question needs a fact checked from the environment (file system, tools, etc.), send a subagent with a fresh context to find it, without inheriting the current conversation; do not ask the user what you can look up yourself. No need to wait as a whole: a question under exploration is still an unsettled prerequisite, and only the downstream questions that depend on it must wait for the subagent's report; ask the rest of the frontier first. *Decisions* belong to the user; hand each decision to them and wait for the answer.

The session is complete only when the necessary decisions in the current scope that affect the approach or acceptance are settled, the frontier is empty, and no silent assumptions remain. Summarize the consensus briefly and wait for the user's confirmation; confirmation only means consensus holds - it does not authorize implementation or starting a follow-up skill. After confirmation, hand control back.
