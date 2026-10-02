# Git Conventions

This page defines the Git workflow used throughout the Commando project.
The goal is to keep development organized, reduce conflicts, and make changes easy to review.

## General Principles

* Do not work directly on `main`.
* The team uses the Shared Repo model: all branches are pushed to the same repository.
* Each task (feature or bug fix) should be implemented on a dedicated branch.
* Keep commits small and focused.
* Avoid combining unrelated changes in the same commit or Pull Request.
* Keep Pull Requests small: they are easier to review and easier to merge.
* Push changes regularly so that work is not kept only locally.
* All changes go through a Pull Request before being merged into `main`.
* Delegate to tools what tools can do: formatting (ktfmt), lint and static analysis (SonarCloud) run automatically in CI.

Branch naming rules are defined in the [[Naming Conventions]] wiki page.
Commit message rules are defined in the Commits section below.

## Starting New Work

Before starting a new task, update your local `main` branch.

```
git checkout main
git pull origin main
```

Then create a dedicated branch.

Example:

```
git checkout -b feature/create-shopping-trip
```

The branch name must follow the conventions defined in the [[Naming Conventions]] page.

## Commits

Commits should represent meaningful units of work. Avoid very large commits containing unrelated changes.

Format the code before committing, so that the CI formatting check passes:

```
./gradlew ktfmtFormat
```

Check what changed:

```
git status
git diff
```

Add only the files related to this change:

```
git add path/to/File.kt
```

or select changes interactively:

```
git add -p
```

Create the commit:

```
git commit -m "feat(trip): Add shopping trip creation"
```

### Commit Message Format

All commit messages follow the Conventional Commits specification. Each message starts with a type (and optionally a scope) that tells what kind of change the commit makes. This makes the history readable at a glance, and lets tools classify commits automatically, for example to generate a changelog or trigger a CI job.

Pull Requests are merged without squashing, so every commit lands on `main` as it is. Each commit message must follow this format.

Structure:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

* **Type** (required): the category of change, from the table below.
* **Scope** (optional): a noun describing the section of the codebase affected, in parentheses, e.g. `auth`, `api`, `ui`.
* **Description** (required): a brief summary of the change, in the imperative ("Add", not "Added"), with no period at the end.
* **Body** (optional): the motivation behind the change and what was done. Separated from the first line by a blank line.
* **Footer** (optional): references to issues (`Closes #42`) or breaking changes (`BREAKING CHANGE: ...`).

Length:

* The first line is at most 50 characters.
* The body is wrapped at 72 characters.

| Type | Use for |
|---|---|
| `feat` | A new feature |
| `fix` | A bug fix |
| `docs` | Documentation only |
| `style` | Formatting, whitespace; no change in behavior |
| `refactor` | Restructuring code without adding a feature or fixing a bug |
| `test` | Adding or updating tests |
| `chore` | Maintenance: dependencies, build configuration, tooling |

Examples:

```
feat(trip): Add shopping trip creation
fix(api): Handle empty request body
docs: Update README setup instructions
test(auth): Add login validation tests
chore: Update Firebase dependencies
```

Example with a body and a footer:

```
fix(trip): Prevent duplicate shopping trips

Pressing the create button twice quickly created two trips.
The button is now disabled while the request is pending.

Closes #42
```

To write a message with a body, run `git commit` without `-m` to open your editor, or chain several `-m` options:

```
git commit -m "fix(trip): Prevent duplicate shopping trips" -m "The create button is now disabled while the request is pending." -m "Closes #42"
```

## Push Conventions

Push your branch regularly to GitHub.

For the first push:

```
git push -u origin feature/create-shopping-trip
```

For later pushes:

```
git push
```

Do not push directly to `main`.

## Keeping a Branch Up to Date

Sync your branch with `main` regularly, and always before marking a Pull Request ready for review.

First update `main`:

```
git checkout main
git pull origin main
```

Then return to your branch:

```
git checkout feature/create-shopping-trip
```

Merge the latest version of `main`:

```
git merge main
```

If conflicts occur, resolve them locally, run the tests again, then push.

## Pull Requests

Open a **Draft Pull Request** early, as soon as the branch has a first meaningful commit. This allows you to:

* get early feedback;
* let CI run on every push without notifying reviewers.

Pull Requests should normally target `main`.

The PR title should be short and clearly describe the change.

Examples:

* `Add shopping trip creation`
* `Fix request validation`
* `Set up Firebase configuration`

The PR description must follow the [[PR Description Template]] and give reviewers context: what changed, why, and how to test it.

Link the related issue in the description (e.g. `Closes #42`).

Each Pull Request should remain focused on one task, feature, or issue whenever possible.

## Before Marking the PR Ready for Review

Before clicking **Ready for review**:

* review your own diff first, as if you were the reviewer;
* write or update tests for the change;
* make sure the project builds successfully;
* make sure all tests pass;
* make sure CI checks pass;
* verify that the PR contains only relevant changes;
* update the branch with `main` and resolve merge conflicts;
* add screenshots when relevant for UI changes;
* link the related issue when applicable.

Then mark the PR as ready and request reviewers.

## Choosing Reviewers

At least one team member must review the Pull Request before it is merged.

Pick reviewers with care:

* the author of the code you modified;
* a teammate who knows this part of the app;
* anyone else affected by the change.

State in the PR description what reviewers should focus on (functionality, design, performance, ...).

## Code Review

Reviewers should focus on:

* correctness;
* design and architecture;
* complexity and readability;
* naming;
* comments and documentation;
* maintainability;
* tests;
* possible regressions;
* consistency with project conventions.

Formatting and style are checked by CI (ktfmt, lint), not by reviewers.

Review at most 200–500 lines per hour, and no more than one hour at a time.

Reviewers should review promptly and give an explicit decision: **Comment**, **Approve**, or **Request changes**.
Comments should be clear and constructive, phrased as opportunities for improvement rather than defects.

The detailed process is described in the [[Code Review]] wiki page.

## Addressing Review Comments

If changes are requested, update the same branch.

Example:

```
git add path/to/TripValidator.kt
git commit -m "refactor(trip): Extract trip validation helper"
git push
```

Describe the actual change rather than writing "Address review comments": since commits are not squashed, this message stays in the history of `main`.

The existing Pull Request will automatically update. Re-request a review once all comments are addressed.
Do not create a new Pull Request just to address review comments.

## Merging

A Pull Request can be merged once:

* at least one review is approved;
* CI checks pass;
* merge conflicts are resolved;
* requested changes have been addressed.

The **author** merges the Pull Request using **Create a merge commit** (no squash merge), so every commit stays distinct on `main`.

After merging, delete the branch on GitHub, then clean up locally:

```
git checkout main
git pull origin main
git branch -d feature/create-shopping-trip
```

## Typical Workflow

```
Update main
    ↓
Create branch
    ↓
Implement task + write tests
    ↓
Commit and push regularly
    ↓
Open Draft PR (CI runs on every push)
    ↓
Update branch with main
    ↓
Self-review
    ↓
Mark ready for review
    ↓
Code review  <────────────────────┐
    ↓                             │
Changes requested or CI fails?    │
    ├── yes → Fix, commit, push ──┘
    ↓ no
Approved + CI green
    ↓
Author merges PR (merge commit)
    ↓
Delete branch
```