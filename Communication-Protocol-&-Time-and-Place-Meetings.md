# Communication Protocol & Time and Place Meetings

Stand-up meetings will take place on **<DAY AND TIME>** and **<DAY AND TIME>** at **<PLACE>**.

For communication, the Commando team will primarily use Discord.

GitHub Issues, Pull Requests and the Scrum Board will be used to track development work and technical discussions related to the repository.

## Protocol for Handling Complex Merges & Potential Conflicts

### 1. Prevention First

Before starting work on a feature or task:

- synchronize the local repository with `main`;
- check that another team member is not working on the same task;
- create an appropriately named branch;
- keep branches short-lived whenever possible.

### 2. Conflict Detected

If a merge conflict occurs:

- do not push partially resolved code;
- identify the branches involved;
- identify which files are conflicting;
- contact the developer responsible for the affected code when necessary.

For more complex conflicts, the developer should post a short message on Discord indicating:

- branches involved;
- files involved;
- nature of the conflict;
- team members concerned.

### 3. Resolution Attempt

For simple conflicts, the developer may resolve the conflict directly.

For conflicts affecting application logic, architecture or several features, the relevant team members should briefly discuss the correct resolution before merging.

### 4. Verification

After resolving a conflict:

- build the application;
- run the relevant tests;
- verify that existing functionality still works;
- verify the affected screens manually when necessary.

### 5. Retrospective Check

Repeated conflicts should be discussed during a sprint retrospective.

If necessary, the team can modify its branching strategy, task distribution or communication process to avoid similar conflicts during later sprints.