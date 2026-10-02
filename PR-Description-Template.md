# PR Description Template

When creating a Pull Request, the author should clearly explain what the change introduces and why it is necessary.
A clear PR description gives reviewers the context they need to understand the change without having to inspect the entire implementation first.

Please follow the What / Why / How structure.

## Template

### What

Describe what this Pull Request changes.

### Why

Explain why this change is needed.
Mention the corresponding user story, bug, or technical requirement when relevant.

### How

Briefly describe how the change was implemented.
Do not explain every line of code. Focus on the important technical decisions.

### Testing

Explain how the change was tested, and how reviewers can test it themselves.

### Review Focus

Tell reviewers what to focus on, e.g. functionality, design, performance, or a specific part of the code.

### Screenshots

For UI changes, include screenshots whenever they help reviewers understand the result.

### Related Issue

Reference the corresponding GitHub Issue, e.g. `Closes #42`.
The issue is then closed automatically when the PR is merged.

### Notes

Mention:

* known limitations;
* unfinished parts;
* future work;
* technical decisions reviewers should know about;
* whether AI tools were used to assist with code, documentation, or design.

### Checklist

Before marking the PR ready for review:

- [ ] I reviewed my own diff.
- [ ] Tests were written or updated for the change.
- [ ] The project builds successfully.
- [ ] All tests pass.
- [ ] CI checks pass.
- [ ] The branch is up to date with `main` and has no merge conflicts.
- [ ] The PR only contains changes related to its task.
- [ ] New code follows the [[Naming Conventions]].
- [ ] Commit messages follow the Conventional Commits format.
- [ ] UI changes have been manually checked.
- [ ] Screenshots are included when relevant.
- [ ] The associated issue is referenced.