---
name: release-notes-drafter
description: Drafts user-facing release notes from a merged change list, separating customer impact from internal chores. Use when writing release notes, a changelog entry, or a launch blurb from pull requests or commit subjects.
version: 1.0.0
author: developer-experience
license: Apache-2.0
compatibility: Any product with a tagged release and a list of merged changes
metadata:
  category: developer-communications
  complexity: simple
  variety: single-file
---

# Release Notes Drafter

Turn a list of merged pull requests into notes a customer can act on. Lead with what changed for them. Keep internal refactors out of the public section.

## When to Use

- When cutting a release and the source material is pull request titles.
- When a changelog entry should follow the same sections every version.
- When a launch blurb needs a short form of the same notes.
- When deciding whether a change is a breaking change that must be called out above the feature list.

## Inputs to collect

- Product name and version being released.
- The previous version, so the range is explicit.
- Merged pull requests or commit subjects in that range.
- Any migration step support or success already agreed to.

If a title is only `fix stuff`, read the pull request body before classifying it. Do not invent customer impact the diff does not support.

## Classification

| Bucket | Goes in the notes when |
| :--- | :--- |
| Breaking | A customer must change a call, a config key, a field, or a default |
| Added | A new capability the customer can use |
| Changed | Behavior of an existing capability changed, and old usage still works |
| Fixed | A bug the customer could have hit is gone |
| Security | A vulnerability was fixed and the customer needs to upgrade. No exploit detail |
| Internal | Refactors, test-only changes, dependency bumps with no behavior change. Omit from the public notes |

A dependency bump is `Fixed` or `Security` only when the pull request says which customer-facing bug or advisory it addresses. Otherwise it is internal.

## Write in this order

1. One sentence: what this version is for. Name the audience (API clients, admins, or end users).
2. Breaking changes, each with the old behavior, the new behavior, and the migration step.
3. Added, Changed, Fixed, and Security, in that order. Skip empty sections.
4. Upgrade step, if one exists: command, flag, or config edit. One concrete action.

Style:

- Present tense, imperative: "Add CSV export", not "Added CSV export" and not "This release adds".
- One change per bullet. Name the surface: the endpoint, screen, or setting.
- No ticket ids in the public notes. Keep them in the internal changelog if the repo wants them.
- No adjectives that are not backed by the change ("blazing", "seamless", "just").

## Template

```markdown
# <Product> <version>

<One sentence naming who this is for and the main outcome.>

## Breaking
- **<surface>**: <old behavior>. <new behavior>. Migration: <concrete step>.

## Added
- <capability> in <surface>.

## Changed
- <what is different> in <surface>. Existing <usage> still works.

## Fixed
- <bug the customer could see> in <surface>.

## Security
- Upgrade to <version> to receive the fix for <component>. See <advisory id>.

## Upgrade
- <one command or config change>
```

Omit a section that has no bullets. If there is no breaking change and no upgrade step, say "No migration steps." after the opening sentence so readers do not hunt for one.

## Example

Input titles:

- feat: export invoices as CSV from the billing page
- fix: tax rounding on EUR invoices off by one cent
- refactor: split billing controller
- chore: bump lint tool

Output:

```markdown
# Billing 2.4.0

Accounts payable teams can download a CSV of invoices from the billing page. No migration steps.

## Added
- CSV export on the billing page. The file includes invoice id, currency, and total.

## Fixed
- EUR invoice tax rounding no longer drops one cent on totals that end in 0.005.
```

The controller split and the lint bump stay out of the public notes.
