# Branches

We follow consistent Git branch naming conventions throughout the Commando project.

## Basic Rules

- Branch names must use lowercase letters.
- Words must be separated using hyphens.
- Use only alphanumeric characters and hyphens in branch names.
- Do not use consecutive hyphens.
- Do not end branch names with a hyphen.
- Branch names should remain short and descriptive.
- Spaces and underscores should not be used.
- The branch name should clearly indicate the purpose of the work.

Examples:

`feature/create-shopping-trip`

`fix/request-validation`

`docs/update-wiki`

`setup/firebase`

## Prefixes

### Feature Branches

Used to implement new functionality.

Prefix:

`feature/`

Example:

`feature/create-shopping-trip`

### Fix Branches

Used to fix bugs.

Prefix:

`fix/`

Example:

`fix/login-validation`

### Test Branches

Used mainly for test-related changes.

Prefix:

`test/`

Example:

`test/trip-repository`

### Documentation Branches

Used to modify documentation.

Prefix:

`docs/`

Example:

`docs/update-architecture`

### Refactoring Branches

Used for internal code improvements that do not introduce new functionality.

Prefix:

`refactor/`

Example:

`refactor/trip-repository`

### Setup Branches

Used for project setup, tooling, configuration, or infrastructure changes.

Prefix:

`setup/`

Examples:

`setup/firebase`

`setup/ci`

`setup/sonarcloud`

---

# Kotlin Naming

Kotlin naming conventions should be followed throughout the application.

## Classes and Composables

Use PascalCase.

Examples:

`ShoppingTripViewModel`

`CreateTripScreen`

`ShoppingRequestRepository`

## Variables and Functions

Use camelCase.

Examples:

`currentUser`

`createShoppingTrip()`

`loadRequests()`

## Constants

Use uppercase snake case.

Example:

`MAX_REQUESTS`

---

# Commit Naming

Commit messages should remain short, clear, and descriptive.

We follow a Conventional Commits-inspired format:

`type: Description`

Common types include:

- `feat`
- `fix`
- `test`
- `docs`
- `refactor`
- `chore`

Examples:

`feat: Add shopping trip creation`

`fix: Validate empty shopping request`

`test: Add trip repository tests`

`docs: Update architecture wiki`

`chore: Configure Firebase`

## Commit Message Guidelines

- Use the imperative mood.
- Keep the subject line concise, ideally no longer than 50 characters.
- Capitalize the first letter of the description.
- Use the commit body for additional explanations when needed.
- The body should explain what changed and why.
- Reference the related issue when relevant.

Example:

```text
feat: Add shopping trip creation

Allow users to create a shopping trip and store it in the repository.

Closes #42
```

Avoid vague commit messages such as:

`update`

`changes`

`fix stuff`

`work`