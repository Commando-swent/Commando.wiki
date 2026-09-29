# Pull Request (PR) Description Template

When creating a Pull Request, the author should clearly explain what the change introduces and why it is necessary.

A clear PR description allows reviewers to understand the change without having to inspect the entire implementation first.

Please follow the **What / Why / How** structure.

---

# Template

## What

Describe what this Pull Request changes.

Examples:

- Add the shopping trip creation screen.
- Implement Firebase authentication.
- Fix request validation.

## Why

Explain why this change is needed.

Mention the corresponding user story, bug or technical requirement when relevant.

## How

Briefly describe how the change was implemented.

Do not explain every line of code. Focus on the important technical decisions.

## Testing

Explain how the change was tested.

Examples:

- Unit tests
- Instrumented tests
- Manual UI testing
- Firebase emulator testing

## Screenshots

For UI changes, screenshots should be included whenever they help reviewers understand the result.

## Related Issue

Reference the corresponding GitHub Issue.

Example:

`Closes #42`

## Notes

Mention:

- known limitations;
- unfinished parts;
- future work;
- technical decisions reviewers should know about.

---

# Checklist

Before requesting a review:

- [ ] The project builds successfully.
- [ ] Relevant tests pass.
- [ ] CI checks pass.
- [ ] The PR only contains changes related to its task.
- [ ] New code follows project naming conventions.
- [ ] UI changes have been manually checked.
- [ ] Screenshots are included when relevant.
- [ ] The associated issue is referenced.