# Agentic Development Workflow

Command'o uses AI agents as supervised engineering tools. Agents can acquire context, plan, implement,
verify and review, but a teammate owns every decision and every merged line. The operational rules
live in [`AGENTS.md`](https://github.com/Commando-swent/Commando/blob/main/AGENTS.md); reusable prompts
live in [`docs/agent-workflows.md`](https://github.com/Commando-swent/Commando/blob/main/docs/agent-workflows.md).
Git, PR and contribution mechanics remain in [[Git Conventions]], [[Code review]] and the
[[PR Description Template]].

## Status of this workflow

The team merged the M3 instructions and task checklists on 3 December 2026
([PR #577](https://github.com/Commando-swent/Commando/pull/577)). Use `AGENTS.md` and the
linked checklists when starting a change. The evidence below records the parts of this
workflow exercised in practice.

## Lifecycle

```mermaid
flowchart TD
    I[Issue and acceptance criteria] --> C[Context acquisition]
    C --> P[Focused plan and validation strategy]
    P --> H1{Consequential decision?}
    H1 -- Yes --> A1[Human decision]
    A1 --> P
    H1 -- No --> M[Focused implementation and tests]
    M --> V[Automated and acceptance verification]
    V -->|Failure| M
    V --> R[Independent agent-assisted diff review]
    R -->|Blocking finding| M
    R --> O[Human verification and ownership check]
    O -->|Assumption or gap| P
    O --> D{Human approval}
    D -->|Approved and CI green| G[Human-controlled merge or deployment]
    G --> F[Capture recurring lessons]
    F -->|Documented pattern, not one-off| U[Update instructions or checklist]
    U --> C
```

### 1. Context acquisition

The agent reads `AGENTS.md`, the selected issue and acceptance criteria, then follows its documentation
map. It inspects existing implementation, callers, interfaces, fakes and tests before proposing edits.
The first handoff names dependencies, risks, unresolved assumptions and the authoritative sources used.
This progressive loading keeps context relevant without hiding task-specific contracts.

### 2. Planning and human checkpoint

The plan identifies affected files and architectural boundaries, the smallest viable change and the
tests that will prove it. Product behavior, public architecture, repository contracts, dependencies,
data changes, mixed-version rollout and deployment are consequential decisions: an agent surfaces
options and evidence, but a teammate decides.

### 3. Implementation

The agent reuses existing repositories, fakes, fixtures, tags and resources; preserves contracts; adds
meaningful regression tests; and avoids unrelated refactors. Parallel agents may perform independent
read-only searches, but only one owner edits a given file set. Conflicting branches are reconciled by
the human owner using the existing Wiki protocol.

### 4. Verification

Checks are selected from the changed contract, not run as ceremony. JVM behavior normally needs a
focused test plus `./gradlew check`; Firestore authorization or persisted transitions need the
production-rule emulator profiles; navigation, lifecycle, sensor and Compose integration may need
`connectedCheck`. The agent records exact commands, outcomes, skipped checks and the acceptance
criteria exercised. It never converts a skipped check into a pass.

### 5. Independent agent-assisted review

A fresh context receives the issue, repository documentation and diff, rather than the implementer's
reasoning. It reviews correctness, security, concurrency, architecture, test quality, fake/production
parity, duplication and unnecessary complexity. Findings cite code evidence and are classified as
blocking or optional. The reviewer agent cannot approve or merge.

### 6. Human verification and ownership

The developer checks the implementation, assumptions, important trade-offs and actual verification.
They must understand how the change interacts with authentication, session isolation, repositories,
Firestore rules, offline behavior, navigation and adjacent features—not only the edited function.
Approval, push, merge, release, migration and deployment stay human-controlled.

### 7. Feedback and maintenance

After review changes, rerun the affected checks and repeat independent review for changed risk. A
recurring, evidence-backed mistake may justify a concise `AGENTS.md` rule or reusable checklist update;
a one-off preference does not. Review agent documentation when architecture, CI or project contracts
change so instructions do not fossilize.

## Orchestration and context techniques

| Technique | Use when | Benefit | Limit / guardrail |
| --- | --- | --- | --- |
| Progressive documentation loading | Every task | Smaller, more relevant context | The issue and `AGENTS.md` are never optional |
| Fresh implementation/review contexts | Non-trivial or risky diffs | Reduces confirmation bias | Review still needs surrounding code, not only a patch |
| Parallel read-only investigation | Independent code, docs or PR-history questions | Faster evidence collection | Do not allow concurrent edits to overlapping files |
| Separate planning, implementation and verification | Scope or risk is non-trivial | Makes assumptions and proof explicit | Avoid ceremony for a trivial documentation correction |
| Context-aware test selection | Every behavioral change | Runs the checks capable of finding the expected defect | CI remains the final full-project signal |
| Structured handoff | Every agent contribution | Gives the human evidence for ownership | A summary is not a substitute for reading the diff |

No custom orchestrator or dependency is used. [Codex reads repository `AGENTS.md` automatically](https://developers.openai.com/codex/guides/agents-md/)
from the project root toward the working directory. [Claude Code 2.1.277 or later also reads
`AGENTS.md`](https://code.claude.com/docs/en/memory#agents-md) when no project or ancestor
`CLAUDE.md`/`CLAUDE.local.md` replaces it and its built-in AGENTS plugin is enabled. This repository
currently has no Claude instruction file, so no checked-in configuration is needed. Older or
overridden Claude sessions need a `CLAUDE.md` containing `@AGENTS.md` or the documented Project
instructions setting. `docs/agent-workflows.md` is not an automatically discovered skill; agents open
it through the root instruction or a human prompt.

## Safety and human ownership

Agents must explain significant decisions, assumptions and uncertainty; cite evidence; report actual
test outcomes; flag architecture, security, concurrency and rollout risk; and help the developer
understand app-wide interactions. They must not fabricate results, weaken security or tests, make
unauthorized product/architecture decisions, hide limitations, deploy shared services, approve or
merge their own work, or treat generated code as correct by default.

### Human ownership checklist

- [ ] I can explain the user behavior, implementation and important trade-offs without the agent.
- [ ] I know which UI, ViewModel, model, repository, backend/rules and tests the change touches.
- [ ] I checked authentication, authorization, account switching, offline/retry and stale-result risks.
- [ ] I understand interactions with adjacent features and any mixed-version or deployment constraint.
- [ ] I inspected the diff and regression tests, including failure/denial cases and fake parity.
- [ ] I verified the reported commands and know which checks were not run.
- [ ] I resolved consequential assumptions and retain the final approval/merge/deployment decision.
- [ ] The PR discloses material AI assistance.

## Evidence from recent reviews

These are observed engineering problems, not claims that AI caused them.

| Evidence | Observed problem | Pipeline prevention |
| --- | --- | --- |
| [PR #451 review](https://github.com/Commando-swent/Commando/pull/451#discussion_r4700196384) | “Check payment status” could call payment processing again for `PENDING`/`UNCERTAIN`, risking a duplicate attempt. | Trace UI actions to repository side effects; make reconciliation read-only; assert exact payment call counts. |
| [PR #522 review](https://github.com/Commando-swent/Commando/pull/522#discussion_r4745254338) | A permissive fake turned uncertain states into confirmed ones and missed the committed-write/lost-response case and recreation behavior. | Review fake/production parity; test one-call recovery, shared persisted backing state and Activity recreation. |
| [PR #508 review](https://github.com/Commando-swent/Commando/pull/508#discussion_r4732168367) | Cancellation trusted a payment snapshot loaded when the screen opened, so a later payment could bypass refund preflight until rules rejected it. | Revalidate authoritative state immediately before consequential mutation; test state changes after screen load. |
| [PR #445 review](https://github.com/Commando-swent/Commando/pull/445#discussion_r4696813604) | Rules accepted requester-forged `PENDING`/`UNCERTAIN` states that the synchronous client was not allowed to produce. | Test adversarial direct SDK writes, exact allowed states/fields and denial paths with production rules. |
| [PR #515 review](https://github.com/Commando-swent/Commando/pull/515#discussion_r4736524556) | New event IDs would be rejected by deployed rules without a coordinated cutover. | Stop for a human-owned deployment plan, mixed-version analysis, smoke test and rollback decision. |
| [PR #522 localization review](https://github.com/Commando-swent/Commando/pull/522#discussion_r4745274304) | Tests asserted hard-coded English UI text. | Use stable test tags and Android resources; verify both `values/` and `values-fr/` for user-visible text. |

## Planning validation

On 3 December 2026, an independent fresh agent received [issue #490](https://github.com/Commando-swent/Commando/issues/490)
and the repository documentation, without the drafting context. It made no edits and ran no tests.
This was a **planning-only documentation navigation exercise**. It did not validate implementation,
command execution, CI, independent review quality or end-to-end delivery autonomy.

| Capability | Result | Evidence |
| --- | --- | --- |
| Retrieve relevant context | Partially demonstrated | `AGENTS.md` led to orders, notifications, offline chat, CI and the issue. At the time of the exercise, the new wiki page was unpublished and the diagram covered fewer features. |
| Identify conventions, components and constraints | Demonstrated in planning | It found the Compose/ViewModel/repository boundary, `StateFlow`, account isolation, rules, localization, fake parity, and existing substitution/checklist/chat/notification components. |
| Produce a focused plan | Demonstrated in planning | It reused existing substitution foundations and excluded receipt, refund, payout and broad order refactors. |
| Select meaningful tests | Demonstrated in planning | It selected production-rule emulator, ViewModel, Compose, notification/navigation and two-account journey coverage, including stale, expiry and outsider-denial cases. |
| Recognize human approval points | Demonstrated in planning | It stopped before choosing timeout authority, price application, notification schema, Cloud Functions or deployment. |
| Produce verification/ownership handoff | Partially demonstrated | It selected the correct command families and coordination owner, but a rules-deployment owner and feature cutover/rollback plan were not provided by the issue. |

The exercise flagged three decisions that needed a team owner: timeout and fallback,
how replacement pricing affects frozen order data, and the notification contract.
The team subsequently recorded the implemented behavior in
[issue #490](https://github.com/Commando-swent/Commando/issues/490) and
[Orders & User Interactions](Orders-and-User-Interactions#replacements-and-skipped-items).

## Example from M3

[PR #688](https://github.com/Commando-swent/Commando/pull/688) used Claude Code to implement
and document an Android checkout journey and its emulator-only Stripe substitute. The PR records
local JVM, lint and format checks, explains which checks were left to CI, and received teammate
approval before merge. The M3 release run on `980880e9` passed the Android, Firebase emulator
and other CI jobs. The test uses a stand-in for Stripe's servers and exercises app checkout,
the signed webhook and delivery. Live Stripe sandbox validation is tracked separately.

Sources: [PR checks and review](https://github.com/Commando-swent/Commando/pull/688),
[M3 CI](https://github.com/Commando-swent/Commando/actions/runs/48727422165) and
[sandbox checkout follow-up](https://github.com/Commando-swent/Commando/issues/672).

## M3 documentation contribution

The [M3 documentation rubric](https://github.com/swent-epfl/public/blob/main/project/M3.md)
assesses the team's documentation as a whole. This page covers agent instructions, the contribution
workflow and examples of verification and human review. The planning exercise covers context
discovery and test selection. PR #688 covers agent-assisted implementation, CI and teammate approval
for one feature. Routine use of independent agent reviews and a newcomer completing a contribution
using only the documentation remain to be demonstrated.

AI assistance: OpenAI Codex drafted this page and updated the M3 status and examples.
