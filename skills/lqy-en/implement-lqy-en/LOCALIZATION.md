# implement-lqy-en localization

- Upstream skill: `implement`
- Upstream path: `upstream/mattpocock/skills/engineering/implement`
- Chinese baseline path: `baselines/matt-zh/matt-zh-core/implement-zh`
- Translated from: `skills/matt-lqy-core/implement-lqy` (Chinese LQY installable)
- LQY English installable path: `skills/lqy-en/implement-lqy-en`
- Source commit (original import): `d574778f94cf620fcc8ce741584093bc650a61d3`
- Upstream reviewed commit: `bbadaa631c37af594e5a05c9cefacd9956136b18` (selective LQY adaptation; not a verbatim copy)
- Policy: installable personal LQY layer, translated into English from the Chinese LQY installable and self-contained. Keep this file updated when upstream, the zh baseline or the Chinese LQY installable changes.
- LQY policy: delegate the complete review lifecycle to `$code-review-lqy-en` as the single source of truth; oversized work ships a green increment and returns for re-splitting.
- Role-based disclosure: `SKILL.md` retains implementation, Spec/Ticket authority, pause/resume, worker permissions and oversized-stop criteria. Delegated workers hand off evidence without loading final-delivery instructions. Single-ticket users and Ralph workers without a separate integrator are delivery owners: they read `DELIVERY.md` after related tests and before formal review, including Feature setup before the review snapshot. Review/Git/issue contracts are unchanged; the parallel entry reads its Feature section without repeating delivery.
- Ticket adaptation: workers may document and revise their current Ticket within the confirmed parent Spec without renewed human approval. Spec changes pause only that Ticket and downstream dependents; existing open/ready/needs-info and blocker semantics persist the pause. Human decisions and required Spec revisions must land before resumption; no new pause service or protocol fields.
- Authorized Ralph worker may explicitly load this skill; Ralph alone schedules batches, without a new dispatch layer.
- Design gate: invoke `$codebase-design-lqy-en` only when a Ticket changes Module, Interface, Seam, or knowledge ownership.
- Enabled projects follow the shared Feature pointer and index/commit gate. The gate defaults on without prior setup or activation markers. After a real capability passes its business tests, the delivery owner enables it before review, including records and gate assets in that delivery without rerunning setup. Workers only hand off readiness/evidence; explicit opt-outs remain respected and unready projects defer installation. Freshness does not replace tests or review.
- LQY anti-defensive coding: implement only user-visible Ticket behavior; validation status goes in the delivery comment, not code, README or product state.
