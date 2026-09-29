# Git Conventions

This page defines the Git workflow used throughout the Commando project.

The goal is to keep development organized, reduce conflicts, and make changes easy to review.

---

# General Principles

- Do not work directly on `main`.
- Each task should be implemented on a dedicated branch.
- Keep commits small and focused.
- Avoid combining unrelated changes in the same commit or Pull Request.
- Push changes regularly so that work is not kept only locally.
- All significant changes should go through a Pull Request before being merged into `main`.

Branch and commit naming rules are defined in the **Naming Conventions** wiki page.

---

# Starting New Work

Before starting a new task, update your local `main` branch.

```bash
git checkout main
git pull origin main
```

Then create a dedicated branch.

Example:

```bash
git checkout -b feature/create-shopping-trip
```

The branch name must follow the conventions defined in the **Naming Conventions** page.

---

# Commits

Commits should represent meaningful units of work.

Before committing:

```bash
git status
```

Add the relevant files:

```bash
git add .
```

Create the commit:

```bash
git commit -m "feat: Add shopping trip creation"
```

Commit messages must follow the conventions defined in the **Naming Conventions** page.

Avoid very large commits containing unrelated changes.

---

# Push Conventions

Push your branch regularly to GitHub.

For the first push:

```bash
git push -u origin feature/create-shopping-trip
```

For later pushes:

```bash
git push
```

Do not push directly to `main`.

---

# Keeping a Branch Up to Date

Before opening a Pull Request, make sure the branch is up to date with `main`.

First update `main`:

```bash
git checkout main
git pull origin main
```

Then return to your branch:

```bash
git checkout feature/create-shopping-trip
```

Merge the latest version of `main`:

```bash
git merge main
```

If conflicts occur, resolve them locally before pushing.

---

# Pull Requests

A Pull Request should be opened when the task is ready for review.

Pull Requests should normally target:

`main`

The PR title should be short and clearly describe the change.

Examples:

`Add shopping trip creation`

`Fix request validation`

`Set up Firebase configuration`

The PR description must follow the **PR Description Template**.

Each Pull Request should remain focused on one task, feature, or issue whenever possible.

---

# Before Requesting Review

Before requesting a review:

- make sure the project builds successfully;
- make sure relevant tests pass;
- make sure CI checks pass;
- verify that the PR contains only relevant changes;
- resolve merge conflicts;
- add screenshots when relevant for UI changes;
- reference the related issue when applicable.

---

# Code Review

At least one team member should review the Pull Request before it is merged.

Reviewers should focus on:

- correctness;
- readability;
- architecture;
- maintainability;
- tests;
- possible regressions;
- consistency with project conventions.

The detailed process is described in the **Code Review** wiki page.

---

# Addressing Review Comments

If changes are requested, update the same branch.

Example:

```bash
git add .
git commit -m "fix: Address review comments"
git push
```

The existing Pull Request will automatically update.

Do not create a new Pull Request just to address review comments.

---

# Merging

A Pull Request can be merged once:

- required reviews are approved;
- CI checks pass;
- merge conflicts are resolved;
- requested changes have been addressed.

After merging, the branch should be deleted if it is no longer needed.

---

# Typical Workflow

The standard workflow is:

```text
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

Example:

```bash
git checkout main
git pull origin main

git checkout -b feature/create-shopping-trip

# Make changes

git add .
git commit -m "feat: Add shopping trip creation"

git push -u origin feature/create-shopping-trip
```

Before opening the Pull Request:

```bash
git checkout main
git pull origin main

git checkout feature/create-shopping-trip
git merge main

git push
```

Then create the Pull Request on GitHub, request a review, wait for CI checks to pass, and merge the PR.