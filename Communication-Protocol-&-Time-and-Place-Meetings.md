# Communication Protocol & Time and Place Meetings

## Meetings

The team holds at least two stand-ups a week, outside the Friday meeting with the coaches. At least one of them is in person.

Each stand-up lasts at most 15 minutes. Each team member briefly answers three questions:

* What did I do since the last stand-up?
* What will I do until the next one?
* Is anything blocking me?

Stand-ups are not for discussion: problems raised are discussed afterwards with the people concerned.

## Communication Channels

For communication, the Commando team will primarily use Discord.

GitHub Issues, Pull Requests and the Scrum Board will be used to track development work and technical discussions related to the repository.

## Protocol for Handling Complex Merges & Potential Conflicts

### 1. Prevention First

Before starting work on a feature or task:

* synchronize the local repository with `main`;
* check on the Scrum Board that no other team member is working on the same task, and assign the task to yourself;
* create an appropriately named branch (see [[Naming Conventions]]);
* keep branches short-lived whenever possible.

While working on the task:

* merge `main` into your branch regularly (see [[Git Conventions]]);
* keep Pull Requests small and focused.

### 2. Conflict Detected

Conflicts are resolved locally, in the feature branch, by the author of the branch.

If a merge conflict occurs:

* do not push partially resolved code;
* identify the branches involved;
* identify which files are conflicting;
* contact the developer responsible for the affected code when necessary.

If you are unsure how to resolve the conflict, cancel the merge with `git merge --abort` and ask for help.

For more complex conflicts, post a short message on Discord indicating:

* branches involved;
* files involved;
* nature of the conflict;
* team members concerned.

### 3. Resolution Attempt

For simple conflicts, the developer may resolve the conflict directly.

For conflicts affecting application logic, architecture or several features, the relevant team members should briefly discuss the correct resolution before committing it.

### 4. Verification

After resolving a conflict:

* build the application;
* run all tests;
* make sure CI checks pass after pushing;
* verify that existing functionality still works;
* verify the affected screens manually when necessary.

### 5. Retrospective Check

Repeated conflicts should be discussed during the sprint retrospective: what went wrong, what worked well, and how to improve.

If necessary, the team can modify its branching strategy, task distribution or communication process to avoid similar conflicts during later sprints.