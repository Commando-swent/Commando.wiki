# Code Review Process & Expectations

Code reviews are an important part of the Commando development workflow.

Every significant change must go through a Pull Request before being merged into `main`.

The purpose of code review is to maintain code quality, detect bugs early, share knowledge among team members and ensure consistency throughout the application.

## Objectives of a Code Review

- **Find bugs early:** detect mistakes before they reach `main`.
- **Maintain good architecture:** ensure that changes remain consistent with the architecture of the application.
- **Improve readability:** code should remain understandable and maintainable.
- **Share knowledge:** team members should understand the different parts of the Commando codebase.
- **Avoid regressions:** existing functionality should continue working after new changes.
- **Encourage collaboration:** feedback should always concern the code, not the developer.

---

## Code Review Workflow

### 1. Creating a Pull Request

Changes must be developed on a separate branch.

Pull Requests normally target the `main` branch.

Each PR should:

- have a clear and descriptive title;
- explain what was changed;
- explain why the change was necessary;
- focus on one feature, bug fix or task;
- include tests when relevant;
- include screenshots when UI changes are introduced.

Whenever possible, PRs should remain small enough to be reviewed easily.

### 2. Automated Checks

Before a PR can be merged:

- CI checks must pass;
- the project must build successfully;
- relevant automated tests must pass;
- SonarCloud checks must pass when applicable.

### 3. Review Assignment

Each PR must be reviewed by at least one other team member before being merged.

The Scrum Master helps ensure that reviews are not left pending for too long.

### 4. Reviewer Responsibilities

The reviewer should check:

- correctness of the implementation;
- readability and maintainability;
- consistency with the project architecture;
- correct naming;
- unnecessary duplication;
- appropriate tests;
- possible regressions;
- UI consistency when relevant.

Review comments should remain constructive and precise.

Useful prefixes may be used:

- **Blocking:** must be fixed before merging.
- **Question:** clarification is needed.
- **Nitpick:** optional minor improvement.

### 5. Author Responsibilities

The author should:

- respond to review comments;
- make requested changes when appropriate;
- explain decisions when disagreeing with a suggestion;
- resolve conversations once an issue has been addressed.

### 6. Approval and Merge

A PR can be merged when:

- it has the required approval;
- blocking review comments are resolved;
- CI checks pass;
- SonarCloud checks pass when applicable.

Direct pushes to `main` are not part of the normal development workflow.

---

## Expectations for a Good Pull Request

A good Pull Request should:

- be focused on one task;
- have a meaningful title;
- contain a clear description;
- contain understandable commits;
- include appropriate tests;
- avoid unrelated changes;
- pass automated checks.

---

## Example

### Good PR

**Title**

`feat: add shopping trip creation screen`

The PR:

- implements the trip creation interface;
- adds the associated ViewModel state;
- validates required fields;
- includes tests for the new behavior.

### Bad PR

**Title**

`fix stuff`

The PR:

- has no description;
- modifies several unrelated screens;
- introduces a new feature and refactors unrelated code;
- contains no tests.

---

## Final Notes

Code reviews are also a way for team members to learn from each other and maintain a shared understanding of the project.

Feedback should always remain respectful and focused on improving the code.