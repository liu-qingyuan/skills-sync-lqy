# Judging tests

## Good tests

- Verify caller-observable behavior or contract through the current public Interface.
- Use the lowest sufficient level that proves the risk, and run the real target code path.
- Allow Implementation, private helpers, and internal collaboration to be fully refactored without behavior change.
- Names express business behavior or a regression condition, not internal call steps.

## Bad tests

- Test private methods, mock call counts, temporary data shapes, or internal execution order.
- Fail only because of an internal rename or reorganization while production behavior is unchanged.
- Commit to a test structure in bulk for imagined behavior.

Business behavior tests should prefer observing results through the business Interface. Adapter, contract, or storage integration tests may directly inspect the corresponding protocol, schema, or real storage state; this is not bypassing the Interface, because that boundary is itself the test target.
