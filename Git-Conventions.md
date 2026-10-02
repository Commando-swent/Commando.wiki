# Git Conventions

This page defines the Git workflow used throughout the Commando project.
The goal is to keep development organized, reduce conflicts, and make changes easy to review.

## General Principles

- Do not work directly on `main`.
- Each task should be implemented on a dedicated branch.
- Keep commits small and focused.
- Avoid combining unrelated changes in the same commit or Pull Request.
- Push changes regularly so that work is not kept only locally.
- All significant changes should go through a Pull Request before being merged into `main`.

Branch naming rules are defined in the Naming Conventions wiki page.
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

The branch name must follow the conventions defined in the Naming Conventions page.

## Commits

Commits should represent meaningful units of work.
Avoid very large commits containing unrelated changes.

Before committing:

```
git status
```

Add the relevant files:

```
git add .
```

Create the commit:

```
git commit -m "feat(trip): Add shopping trip creation"
```

### Commit Message Format

All commit messages follow the [Conventional Commits](https://www.conventionalcommits.org/) specification.
Each message starts with a type (and optionally a scope) that tells what kind of change the commit makes. This makes the history readable at a glance, and lets tools classify commits automatically, for example to generate a changelog or trigger a CI job.

Pull Requests are merged without squashing, so every commit lands on `main` as it is. Each commit message must follow this format, not only the PR title.

Structure:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

- **Type** (required): the category of change, from the table below.
- **Scope** (optional): the part of the codebase affected, in parentheses, e.g. `auth`, `api`, `ui`.
- **Description** (required): a short summary of the change, in the imperative ("Add", not "Added"), with no period at the end.
- **Body** (optional): why the change was made and what it does. Separated from the first line by a blank line.
- **Footer** (optional): references to issues (`Closes #42`) or breaking changes (`BREAKING CHANGE: ...`).

| Type       | Use for                                                   |
|------------|-----------------------------------------------------------|
| `feat`     | A new feature                                             |
| `fix`      | A bug fix                                                 |
| `docs`     | Documentation only                                        |
| `style`    | Formatting, whitespace; no change in behavior             |
| `refactor` | Restructuring code without adding a feature or fixing a bug |
| `test`     | Adding or updating tests                                  |
| `chore`    | Maintenance: dependencies, build configuration, tooling   |

Examples:

```
feat(trip): Add shopping trip creation
fix(api): Handle empty request body
docs: Update Git Conventions wiki page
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

Before opening a Pull Request, make sure the branch is up to date with `main`.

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

If conflicts occur, resolve them locally before pushing.

## Pull Requests

A Pull Request should be opened when the task is ready for review.

Pull Requests should normally target `main`.

The PR title should be short and clearly describe the change.

Examples:

- `Add shopping trip creation`
- `Fix request validation`
- `Set up Firebase configuration`

The PR description must follow the PR Description Template.

Each Pull Request should remain focused on one task, feature, or issue whenever possible.

## Before Requesting Review

Before requesting a review:

- make sure the project builds successfully;
- make sure relevant tests pass;
- make sure CI checks pass;
- verify that the PR contains only relevant changes;
- resolve merge conflicts;
- add screenshots when relevant for UI changes;
- reference the related issue when applicable.

## Code Review

At least one team member should review the Pull Request before it is merged.

Reviewers should focus on:

- correctness;
- readability;
- architecture;
- maintainability;
- tests;
- possible regressions;
- consistency with project conventions.

The detailed process is described in the Code Review wiki page.

## Addressing Review Comments

If changes are requested, update the same branch.

Example:

```
git add .
git commit -m "refactor(trip): Extract trip validation into a helper"
git push
```

Describe the actual change rather than writing "Address review comments": since commits are not squashed, this message stays in the history of `main`.

The existing Pull Request will automatically update.
Do not create a new Pull Request just to address review comments.

## Merging

A Pull Request can be merged once:

- required reviews are approved;
- CI checks pass;
- merge conflicts are resolved;
- requested changes have been addressed.

After merging, the branch should be deleted if it is no longer needed.

## Typical Workflow

```
Update main
    ↓
Create branch
    ↓
Implement task
    ↓
Commit changes
    ↓
Push branch
    ↓
Update branch with main
    ↓
Create Pull Request
    ↓
Code Review
    ↓
CI checks
    ↓
Merge
    ↓
Delete branch
```