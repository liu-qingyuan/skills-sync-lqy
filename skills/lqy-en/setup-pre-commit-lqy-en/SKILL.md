---
name: setup-pre-commit-lqy-en
disable-model-invocation: true
description: Set up Husky pre-commit hooks in the current repo with lint-staged (Prettier), type checking and tests. Use when the user wants to add pre-commit hooks or commit-time formatting/type checking/testing.
---

# Set Up Pre-Commit Hooks

## What this sets up

- **Husky** pre-commit hook
- **lint-staged** running Prettier on all staged files
- **Prettier** config (if missing)
- **typecheck** and **test** scripts in the pre-commit hook

## Steps

### 1. Detect the package manager

Check for `package-lock.json` (npm), `pnpm-lock.yaml` (pnpm), `yarn.lock` (yarn), `bun.lockb` (bun). Use whichever is present. Default to npm if unclear.

### 2. Install dependencies

Install as devDependencies:
```
husky lint-staged prettier
```
### 3. Initialize Husky
```bash
npx husky init
```
This creates the `.husky/` directory and adds `prepare: "husky"` to package.json.

### 4. Create `.husky/pre-commit`

Write this file (no shebang needed for Husky v9+):
```
npx lint-staged
npm run typecheck
npm run test
```
**Adapt**: replace `npm` with the detected package manager. If the repo has no `typecheck` or `test` script in package.json, omit those lines and tell the user.

### 5. Create `.lintstagedrc`
```json
{
  "*": "prettier --ignore-unknown --write"
}
```
### 6. Create `.prettierrc` (if missing)

Only create it if no Prettier config exists. Use these defaults:
```json
{
  "useTabs": false,
  "tabWidth": 2,
  "printWidth": 80,
  "singleQuote": false,
  "trailingComma": "es5",
  "semi": true,
  "arrowParens": "always"
}
```
### 7. Verify

- [ ] `.husky/pre-commit` exists and is executable
- [ ] `.lintstagedrc` exists
- [ ] The `prepare` script in package.json is `"husky"`
- [ ] A `prettier` config exists
- [ ] Run `npx lint-staged` to verify it works

### 8. Commit

Stage all changed/created files and commit with the message: `Add pre-commit hooks (husky + lint-staged + prettier)`

This runs through the new pre-commit hooks - a good smoke test that everything works.

## Notes

- Husky v9+ doesn't need shebangs in hook files
- `prettier --ignore-unknown` skips files Prettier can't parse (images, etc.)
- The pre-commit runs lint-staged first (fast, staged files only), then the full typecheck and tests
