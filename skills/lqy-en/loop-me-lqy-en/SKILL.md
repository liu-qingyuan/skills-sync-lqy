---
name: loop-me-lqy-en
disable-model-invocation: true
description: Grill me about specs for the workflows I want to build, within the current workspace.
---

Run a stateful `/grilling-lqy-en` session whose only output is **workflow** specs. Use the strict grilling discipline - ask one question at a time, each with a recommended answer attached - aimed at the vocabulary and goal below. Create, edit and delete specs as the questions get resolved.

## The loop lens

A **loop** is a recurring pattern in the user's life: their career, their week, their morning, a single repeated activity. Picturing a life as loops within loops reveals how predictable its activities really are - which is what makes them worth **delegating**. Use the lens to find loops worth specifying, and propose loops the user hasn't noticed.

A **workflow** is the spec of one loop, made real. You run a workflow on a loop - the loop is its running instance. Workflows live in `workflows/*.md` and are the source of truth.

## Vocabulary

A shared language, reached for only when a workflow calls for it - never a checklist. **Mandate nothing structural**: a workflow needs no AI, no checkpoint and no schedule unless the facts show it does.

- **Trigger** - what fires each run: an **event** (a new email, a new issue) or a **schedule** (every morning). Event triggers are usually more efficient.
- **Checkpoint** - a human-in-the-loop point where the user is asked to verify or decide. Some workflows have none and run autonomously; some use no AI at all.
- **Push right** - defer the checkpoint as far as it will go. Do maximal work before involving the human, so they are asked once, with everything prepared.
- **Brief** - what a checkpoint presents: a tight, decision-ready summary - what was produced, why, and a link to the asset itself - never the raw output. The user reads the brief, not the draft. Speed of review is imperative.

## Definition of done

A workflow spec is done when an implementer could build it without asking a single question. Grill until then; nothing is done while a question remains.

## The workspace

- `workflows/*.md` - one spec per workflow.
- `NOTES.md` - raw notes on the user's world: the tools they use, the channels they process, and their own terminology. When it is empty or thin, interview them about their world before specifying anything. When fuzzy terms surface, sharpen them into canonical terms and record them here.
