# Branches

We follow consistent Git branch naming conventions throughout the Commando project.

## Basic Rules

- Branch names must use lowercase letters.
- Words must be separated using hyphens.
- Branch names should remain short and descriptive.
- Spaces and underscores should not be used.
- The branch name should clearly indicate the purpose of the work.

Examples:

`feature/create-shopping-trip`

`fix/request-validation`

`docs/update-wiki`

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

# Commits

Commit messages should remain short and descriptive.

The recommended format is:

`type: short description`

Common types include:

- `feat`
- `fix`
- `test`
- `docs`
- `refactor`
- `chore`

Examples:

`feat: add shopping trip creation`

`fix: validate empty shopping request`

`test: add trip repository tests`

`docs: update wiki architecture`

Commit messages should describe the change clearly enough for another developer to understand the history of the project.