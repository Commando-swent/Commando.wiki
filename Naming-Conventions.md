# Naming Conventions

## Branches

We follow consistent Git branch naming conventions throughout the Commando project.

### Basic Rules

* Branch names must use lowercase letters.
* Words must be separated using hyphens.
* Use only alphanumeric characters and hyphens in branch names.
* Do not use consecutive hyphens.
* Do not end branch names with a hyphen.
* Branch names should remain short and descriptive.
* Spaces and underscores should not be used.
* The branch name should clearly indicate the purpose of the work.

Examples:

* `feature/create-shopping-trip`
* `fix/request-validation`
* `docs/update-readme`
* `setup/firebase`

### Prefixes

#### Feature Branches

Used to implement new functionality.

Prefix: `feature/`

Example: `feature/create-shopping-trip`

#### Fix Branches

Used to fix bugs.

Prefix: `fix/`

Example: `fix/login-validation`

#### Test Branches

Used mainly for test-related changes.

Prefix: `test/`

Example: `test/trip-repository`

#### Documentation Branches

Used to modify documentation.

Prefix: `docs/`

Example: `docs/update-architecture`

#### Refactoring Branches

Used for internal code improvements that do not introduce new functionality.

Prefix: `refactor/`

Example: `refactor/trip-repository`

#### Setup Branches

Used for project setup, tooling, configuration, or infrastructure changes.

Prefix: `setup/`

Example: `setup/firebase`

## Kotlin Naming

Kotlin naming conventions should be followed throughout the application.

Names must be meaningful: a class, function, or variable name should say what it is or what it does. Avoid unclear abbreviations.

### Classes and Composables

Use PascalCase.

Example: `ShoppingTripViewModel`

### Variables and Functions

Use camelCase.

Example: `currentUser`

### Constants

Use uppercase snake case.

Example: `MAX_REQUESTS`

## Commit Naming

Commit messages follow the Conventional Commits specification:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

Types:

* `feat`: a new feature;
* `fix`: a bug fix;
* `docs`: documentation only;
* `style`: formatting, no change in behavior;
* `refactor`: restructuring code without adding a feature or fixing a bug;
* `test`: adding or updating tests;
* `chore`: maintenance (dependencies, build configuration, tooling).

The scope is optional: a noun describing the section of the codebase affected, in parentheses, e.g. `auth`, `api`, `ui`.

Examples:

* `feat: Add shopping trip creation`
* `fix(api): Validate empty shopping request`
* `test: Add trip repository tests`
* `docs: Update architecture documentation`
* `chore: Configure Firebase`

### Commit Message Guidelines

* Use the imperative mood.
* Keep the subject line at most 50 characters.
* Capitalize the first letter of the description, with no period at the end.
* Separate the subject from the body with a blank line.
* Use the body for additional explanations when needed: what changed and why.
* Wrap the body at 72 characters.
* Use the footer to reference the related issue (`Closes #42`) or a breaking change (`BREAKING CHANGE: ...`).

Example:

```
feat: Add shopping trip creation

Allow users to create a shopping trip and store it in the repository.

Closes #42
```

Avoid vague commit messages such as:

* `update`
* `changes`
* `fix stuff`
* `work`

Full rules and more examples are in the [[Git Conventions]] page.