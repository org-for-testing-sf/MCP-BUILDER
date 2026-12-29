---
name: repo2-conventional-commit-helper
description: Formats semantic Conventional Commits from staged diffs with Breaking Change detection. Use when drafting commit messages, formatting git commits, or generating PR descriptions.
version: 1.0.0
author: agent-registry
license: Apache-2.0
compatibility: Universal (any git repository)
metadata:
  category: git-workflow
  complexity: simple
  variety: single-file
---

# Conventional Commit Helper

Analyzes git diffs, file modifications, and staged changes to construct concise, standardized commit messages adhering to the **Conventional Commits 1.0.0** specification.

## When to Use

- When preparing a git commit message from staged changes or working directory diffs.
- When transforming a conversational description of work into a semantic commit title and body.
- When evaluating whether a change constitutes a `BREAKING CHANGE`.
- When generating clean PR titles that follow repository squash-merge standards.

## Commit Structure

```text
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

### 1. Types

Select exactly one primary type that best reflects the primary purpose of the change:

| Type | Intent | Example |
| :--- | :--- | :--- |
| `feat` | A new user-facing or API feature | `feat(auth): add pkce support for oauth2 flow` |
| `fix` | A bug fix | `fix(routing): prevent null pointer on empty query params` |
| `refactor` | Code restructuring without feature addition or bug fix | `refactor(logger): migrate to structured json output` |
| `perf` | Performance improvement | `perf(cache): memoize parsed ast tokens` |
| `test` | Adding or correcting tests | `test(order): add integration tests for checkout retry` |
| `docs` | Documentation changes only | `docs(readme): update deployment prerequisites` |
| `style` | Formatting, whitespace, semicolon fixes (no logic change) | `style(lint): format imports according to pep8` |
| `build` | Changes to build system, dependencies, or package configs | `build(deps): bump spring-boot from 3.2.0 to 3.3.1` |
| `ci` | Changes to CI/CD workflows and automation scripts | `ci(actions): add quality gate check to pull request flow` |
| `chore` | Maintenance tasks not modifying src or test files | `chore: update release version to 2.4.0` |

### 2. Scope Rules

- Optional but strongly encouraged when changes are localized to a specific module, package, or component.
- Always use lowercase, alphanumeric characters, hyphens, or underscores (e.g., `(auth)`, `(api-gateway)`, `(db)`).
- Omit scope if the change touches cross-cutting layers across the entire repository.

### 3. Subject Line Rules

- Use the imperative present tense: `"add"`, `"fix"`, `"update"`, never `"added"`, `"fixing"`, `"updates"`.
- Do NOT capitalize the first letter after the colon.
- Do NOT end the subject line with a period.
- Keep the subject line under 72 characters.

### 4. Body & Footers

- Separate the subject from the body with a single blank line.
- Explain the **why** and **what**, not the obvious mechanics.
- Wrap body lines at 72–80 characters.
- Breaking changes must be declared in the footer or indicated with an exclamation mark after the type/scope:
  ```text
  feat(api)!: remove deprecated v1 user endpoints

  BREAKING CHANGE: The /v1/users and /v1/users/{id} endpoints have been removed.
  Use /v2/users instead.
  ```
- Link issue tracking tickets in the footer using the repo standard (e.g., `Fixes #123`, `Closes PROJ-456`, or `@W-12345678`).

## Step-by-Step Procedure

1. **Inspect Changes**: Run `git status` and `git diff --cached` (or inspect provided files/diffs).
2. **Identify Primary Intent**: Categorize the changes into a single conventional type. If multiple independent changes exist, advise splitting into separate commits.
3. **Determine Scope**: Pinpoint the affected subsystem, module, or directory.
4. **Scan for Breaking Changes**: Check for removed fields, altered API contracts, deleted endpoints, or changed default values.
5. **Draft Message**: Format into the standard schema.
6. **Verify Constraints**: Ensure imperative tense, character limits, no trailing period in subject line, and clear breaking change notes.
