# Code Review Process & Expectations

Code reviews are an important part of the Commando development workflow.
All changes must go through a Pull Request before being merged into `main`.

The purpose of code review is to maintain code quality, detect bugs early, share knowledge among team members and ensure consistency throughout the application.

## Objectives of a Code Review

* **Find bugs early**: detect mistakes before they reach `main`.
* **Maintain good architecture**: ensure that changes remain consistent with the architecture of the application.
* **Improve readability**: code should remain understandable and maintainable.
* **Share knowledge**: team members should understand the different parts of the Commando codebase.
* **Avoid regressions**: existing functionality should continue working after new changes.
* **Encourage collaboration**: feedback should always concern the code, not the developer.

## Code Review Workflow

### 1. Creating a Pull Request

Changes must be developed on a separate branch (see [[Git Conventions]]).
Pull Requests normally target the `main` branch.

Open the PR as a **Draft** early to get feedback and let CI run without notifying reviewers.
Mark it **Ready for review** once the work is complete.

Each PR should:

* have a clear and descriptive title;
* follow the [[PR Description Template]]: what was changed, why, and how to test it;
* focus on one feature, bug fix or task;
* include tests when relevant;
* include screenshots when UI changes are introduced;
* reference the related issue.

Whenever possible, PRs should remain small enough to be reviewed easily.

Before marking the PR ready for review, the author reviews their own diff first.

### 2. Automated Checks

Before a PR can be merged:

* CI checks must pass;
* the project must build successfully;
* all automated tests must pass;
* SonarCloud checks must pass when applicable.

### 3. Review Assignment

Each PR must be reviewed by at least one other team member before being merged.

The author picks reviewers with care:

* the author of the code being modified;
* a teammate who knows this part of the app;
* anyone else affected by the change.

The author states in the PR description what reviewers should focus on.

The Scrum Master helps ensure that reviews are not left pending for too long.

### 4. Reviewer Responsibilities

The reviewer should check:

* correctness of the implementation;
* design and consistency with the project architecture;
* complexity, readability and maintainability;
* correct naming;
* comments and documentation;
* unnecessary duplication;
* appropriate tests;
* possible regressions;
* UI consistency when relevant.

Formatting and style are checked by CI (ktfmt, lint), not by reviewers.

Review at most 200–500 lines per hour, and no more than one hour at a time.

Reviewers should review promptly and give an explicit decision: **Comment**, **Approve**, or **Request changes**.

Review comments should remain constructive and precise, phrased as opportunities for improvement rather than defects.
Useful prefixes may be used:

* **Blocking**: must be fixed before merging.
* **Question**: clarification is needed.
* **Nitpick**: optional minor improvement.

### 5. Author Responsibilities

The author should:

* respond to review comments;
* make requested changes when appropriate, on the same branch;
* explain decisions when disagreeing with a suggestion;
* resolve conversations once an issue has been addressed;
* re-request a review once all comments are addressed.

### 6. Approval and Merge

A PR can be merged when:

* it has the required approval;
* blocking review comments are resolved;
* merge conflicts are resolved;
* CI checks pass;
* SonarCloud checks pass when applicable.

The **author** merges the PR using **Create a merge commit** (no squash merge), then deletes the branch.

Do not push directly to `main`.

## Expectations for a Good Pull Request

A good Pull Request should:

* be focused on one task;
* have a meaningful title;
* contain a clear description following the [[PR Description Template]];
* reference the related issue;
* contain understandable commits that follow the Conventional Commits format;
* include appropriate tests;
* avoid unrelated changes;
* pass automated checks.

## Example

### Good PR

Title: `Add shopping trip creation screen`

The PR:

* implements the trip creation interface;
* adds the associated ViewModel state;
* validates required fields;
* includes tests for the new behavior;
* references the related issue.

### Bad PR

Title: `fix stuff`

The PR:

* has no description;
* modifies several unrelated screens;
* introduces a new feature and refactors unrelated code;
* contains no tests.

## Final Notes

Code reviews are also a way for team members to learn from each other and maintain a shared understanding of the project.
Feedback should always remain respectful and focused on improving the code.