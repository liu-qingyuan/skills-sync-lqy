# Test strategy

Read only when the test level, mock, or contract boundary is unclear. The goal is to prove the current risk with the lowest sufficient level, not to increase the number of tests.

## Levels

- Pure computation and domain rules: unit.
- Multiple real collaborators inside a Module: integration.
- API, event, CLI, tool, provider, storage, or schema boundaries: contract or boundary integration.
- Critical user journeys: E2E; do not use E2E to cover every detail.

Prefer the repository's existing test shapes and commands. Add a higher-level test only when a lower level cannot prove the current risk.

## Mock boundaries

Do not mock the public behavior, contract, Adapter translation, or critical integration boundary currently being verified. Unstable or expensive external systems and hard-to-construct failure scenarios may be faked/mocked/stubbed, but key assumptions should have separate contract or integration evidence.

Inject external dependencies at the composition root or at Module construction; do not make every business caller pass a provider for the sake of tests, and do not create an Interface with no real point of variation just to mock it.

## Contract

Prefer reusing OpenAPI, AsyncAPI, JSON Schema, typed models, Protobuf, or the project's existing format. Non-HTTP boundaries also include stdin/stdout, exit code, stderr, messages, tool, and provider protocols.

Business behavior tests usually assert through the business Interface; Adapter or storage integration tests may inspect the real boundary state directly, because that boundary is itself the test surface.
