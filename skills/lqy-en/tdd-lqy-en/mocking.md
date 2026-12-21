# Mock boundaries

Use only after [TEST-STRATEGY.md](TEST-STRATEGY.md) has decided a test double is needed.

- Mock/fake/stub real external boundaries or hard-to-construct failure scenarios; do not mock the behavior and contract currently being verified.
- Replace external dependencies at the composition root or at Module construction; do not leak a provider parameter into every business call.
- A test double should satisfy the same typed contract; prefer asserting observable results over internal call counts and order.
- Do not create a production Interface just for tests; a Seam must correspond to a real external system, protocol, storage, provider, or point of variation.
