This page explains how Command'o handles accounts, sessions and offline use. It is the entry point for anyone changing sign-in, caching or writes: read it before touching these parts, then follow the links to the detailed pages in the repository.

> AI assistance: drafted with Claude Code from the code on `main` and the existing `docs/` pages; reviewed by the team.

## The two rules everything follows

1. **One account must never see another account's data**, even on a shared phone, offline, or after a quick account switch.
2. **A write the user made must never be silently lost**, even if the connection drops or the user signs out.

Every mechanism below exists to keep one of these two rules.

## Overview

```mermaid
flowchart TD
    A[Welcome / Log in / Sign up] -->|email + password or Google| B{Campus eligible?<br/>verified @epfl.ch}
    B -- no --> V[Verify your email<br/>resend · check again · use another email]
    V -->|verified| B
    B -- yes --> C[Admission<br/>record the account on disk]
    C -->|recorded| D[Session<br/>repositories bound to this account]
    C -->|storage refuses| F[Try again · Sign out]
    D -->|Sign out| E[Freeze writes → check pending writes → sign out → purge cache if safe]
    E --> A
```

| Layer | What it protects | Where |
|---|---|---|
| Campus verification | only verified `@epfl.ch` accounts use the app and write data | `CampusEligibility`, `firestore.rules` (`isCampusVerified`) |
| Session identity | a late result or write from the previous account never reaches the next one | `SessionOrderViewModel.currentUserId`, `SessionGuard` |
| Server confirmation | cached Firestore data is never shown as current | `requireServerConfirmation()`, `Source.SERVER` reads |
| Session cache | offline screens show only this account's confirmed data | `SessionCache` |
| Safe writes | a retry never creates a duplicate; an uncertain write is never reported as failed | transactions with one ID per intent |
| Cache purge | the next account never finds the previous one's documents on disk, without losing queued writes | `FirestoreCachePurger`, `FirestoreWriteGate` |
| Security rules | the server enforces who reads and writes what, whatever the app does | `firestore.rules` |
| Backup policy | a restored phone does not carry the previous installation's private data | `docs/android-backup.md` |

## Authentication

- **Sign-in methods.** Email and password, or Google, through Firebase Authentication. `AuthRepository` is the only entry point; `AuthRepositoryFirebase` maps Firebase errors to `AuthException`, and `FakeAuthRepository` is used in tests.
- **Password reset (#397).** "Forgot password?" sends Firebase's reset email. The confirmation is the same for registered and unknown emails, so the app never reveals whether an account exists. The session is not changed.
- **Campus verification (#529).** An account is eligible only if its email ends exactly in `@epfl.ch` (any case; `sub.epfl.ch` or `epfl.ch.example.com` are refused) and Firebase reports it as verified. `CampusEligibility` holds the rule in the app:
  - sign-up and profile email changes refuse other addresses;
  - signed-in accounts that are not eligible land on "Verify your email" (resend the link, check again, or use another email); a non-campus account can only switch account;
  - after "I've verified my email" and at each session start, the app refreshes the ID token, because the rules read `email_verified` from the token.
- **Security rules mirror it.** `isCampusVerified()` in `firestore.rules` is required for every client create and update. Reads and owners deleting their own data are unchanged, so an unverified legacy account can still remove its data. Never rely on the app check alone.

Details: [README, Password reset and Campus verification](https://github.com/Commando-swent/Commando#password-reset-397).

## Session management

- **The session identity.** Each signed-in account gets its own navigation graph and its own repositories (`rememberSessionDependencies`), all bound to `orders::currentUserId`. It returns the account's UID only while that account is still signed in and not signing out; otherwise `null`.
- **Every repository checks it** before each read and write and again when the result arrives. A call after sign-out or an account change, or a late response from the previous session, returns `PermissionDenied` and no data. A `PermissionDenied` after the session ended may hide a write that already happened: never read it as "not created".
- **Account switch.** Signing out removes the whole authenticated graph; the next account starts with new ViewModels, a new session cache and empty screens. `SessionGuard` remembers that a session ended even if the same account signs back in before a late response arrives.

## Caching

There are two different caches; confusing them is the most common mistake.

| | Firestore's offline cache | `SessionCache` |
|---|---|---|
| Owner | the Firebase SDK | the app, one per account |
| Shared between accounts? | **yes**, one per device | no |
| Contains | every document read, plus pending writes | only values the server confirmed, with their confirmation time |
| Survives | process death (on disk) | navigation and rotation; lost on process death or sign-out |
| Rule | never show it as current or to another account | the only source of offline content on screens |

- **Server confirmation.** Reads that matter use `Source.SERVER`, and listeners reject snapshots that come from the cache or hold pending writes (`requireServerConfirmation()`). Offline, the result is a network error, never another account's cached data.
- **Offline screens.** Trip details, order details, the order history and the order chat fall back to this account's last confirmed copy from `SessionCache`, clearly marked as stale with its time. Definitive errors (not found, permission denied) remove the cached entry.

Details: [docs/session-cache.md](https://github.com/Commando-swent/Commando/blob/main/docs/session-cache.md), [docs/offline-chat.md](https://github.com/Commando-swent/Commando/blob/main/docs/offline-chat.md).

## Synchronization and pending writes

- **Firestore facts.** Offline persistence is on. An offline `set`, `update` or batch is **queued** and sent on reconnection; its task waits with no timeout. A **transaction is never queued**: offline it fails. Cancelling the waiting coroutine does not cancel the write.
- **Safe writes.** Writes that must not be duplicated (chat messages, trip publication) are transactions that create a document only if it is absent, with one ID per user intent reused by every retry. A network error, timeout or cancellation means "uncertain", not "failed": the app keeps the intent and offers a retry with the same ID.
- **Connectivity.** `ConnectivityMonitor.isOnline` drives the offline banner and disables server actions with an explanation. It is a hint only: `true` never means a write succeeded, and `false` never means a pending write failed.

Details: [docs/offline-writes.md](https://github.com/Commando-swent/Commando/blob/main/docs/offline-writes.md), [docs/connectivity.md](https://github.com/Commando-swent/Commando/blob/main/docs/connectivity.md).

### Shopping checklist offline

The checklist shows the current account's last server-confirmed list and its timestamp when offline. A tick made offline or interrupted by a network error stays in the session cache with its operation ID and appears as **Syncing**. Pending ticks survive navigation within the session and are lost at sign-out or process death.

On reconnection, resume or retry, the app reads the server first. It resends the same operation if the relevant row still matches, including its version. A change already confirmed on the server is cleared from the pending list. If the row changed or disappeared, the server's version wins and the user sees that the change was not saved. If the network fails again, the tick stays pending. Checklist writes use a Cloud Function and stay out of the Firestore SDK's offline write queue.

Source: [Checklist reconciliation contract](https://github.com/Commando-swent/Commando/blob/980880e9/docs/offline-writes.md#shopping-checklist-621).

## Sign-out and the cache purge

Because Firestore's disk cache is shared, sign-out deletes it, but only when that cannot erase a write the server has not received (#464, #542, #549):

1. **Admission.** Before an account's repositories exist, its UID is recorded on disk off the main thread (`unconfirmed_uids`). If that fails, the record is removed, which disables purging on this device for good; if even that fails, the session does not start and the screen offers "Try again" or "Sign out".
2. **Freeze.** Sign-out ends the session identity and freezes `FirestoreWriteGate`. Every queued write is handed to the SDK under the gate's lock, so a write handed off before the freeze is counted by the next step, and any later one is refused.
3. **Check.** `waitForPendingWrites`, bounded at 2 seconds, while still signed in; then auth sign-out.
4. **Purge.** Only if the check passed and no account on the device may still have queued writes: `terminate()` then `clearPersistence()`. The next account waits behind a progress indicator until both finish.

Otherwise the cache and its queued writes stay, and the reason is logged. Details and limits: [docs/session-cache.md, "Firestore cache purge on sign-out"](https://github.com/Commando-swent/Commando/blob/main/docs/session-cache.md#firestore-cache-purge-on-sign-out).

## Security

- **Firestore rules** decide every access: owners and participants only, campus verification for writes, field-level checks on updates. Emulator tests (`firestoreSecurity` profile) run the real `firestore.rules` for each collection.
- **Rules are deployed by hand** (`firebase deploy --only firestore:rules --project command-o`): merging to `main` does not put them online. Check the live rules in the Firebase console before deploying, since a deploy activates everything merged since the last one.
- **Android backup** excludes app-managed files, the Firebase session and the Firestore cache from backup and device transfer: a restored phone starts signed out. See [docs/android-backup.md](https://github.com/Commando-swent/Commando/blob/main/docs/android-backup.md).
- **Tests across accounts.** `AccountIsolationJourneyTest` and `OfflineOrderHistoryJourneyTest` sign two accounts in and out on the same device against the Firebase emulators and check that nothing leaks.

## Known limits

- A sign-out triggered outside the app (for example a revoked token) does not purge the cache.
- An updated install whose history is unknown, or an account that never signs back in, keeps purging disabled on that device.
- Profile photo writes and some location stop/cleanup writes can still enter the Firestore SDK queue. Order creation uses a transaction and can be retried with the same intent from the order review screen. Checklist ticks stay in memory until they can be reconciled with the server.
- `SessionCache` is memory only: offline content does not survive a cold start.

## Where to look in the code

| Topic | Code |
|---|---|
| Sign-in, reset, verification | `model/authentication/AuthRepository*.kt`, `CampusEligibility.kt`, `ui/auth/` |
| Session and token refresh | `ui/session/SessionViewModel.kt`, `SessionGuard.kt`, `ui/navigation/SessionDependencies.kt` |
| Session cache | `data/cache/SessionCache.kt` |
| Cache purge | `data/cache/FirestoreCachePurger.kt`, `FirestoreWriteGate.kt`, `CachePurgeViewModel` in `ui/navigation/CommandoApp.kt` |
| Connectivity | `data/connectivity/ConnectivityMonitor.kt`, `ui/components/ConnectivityBanner.kt` |
| Rules | `firestore.rules`, `app/src/test/.../emulator/firestore/security/` |

AI assistance for the M3 checklist update: OpenAI Codex.
