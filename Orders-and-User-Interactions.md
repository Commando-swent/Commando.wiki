# Orders & User Interactions

Checked on **3 December 2026** against [`main` at `01063df7`](https://github.com/Commando-swent/Commando/tree/01063df7318292b6727e8f76fdf0a03d3f345d62). This page explains the implemented journeys and business rules. Contracts and open integrations are identified separately; merged code does not establish deployment to the shared Firebase project.

## Roles and shared rules

- The **Commando** owns a shopping trip. The **requester** places an order on somebody else's trip. A person can use either role on different trips; changing the app's mode does not grant ownership of another user's data.
- Trusted participant identities come from the stored order and trip and the authenticated session, rather than caller-supplied IDs.
- Amounts use integer CHF cents. An order contains 1–5 distinct products, with positive integer quantities; quantities do not count towards the distinct-product limit.
- New orders require a PUBLISHED trip with a future departure. Self-orders are forbidden. Stored history remains available according to participant permissions.
- Status changes use authoritative repository operations and Firestore rules. A stale screen cannot authorize a forbidden transition. Conflicts return the stored outcome rather than overwriting another device's action.

Detailed rules: [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/ORDERS_FIRESTORE.md) and [Firestore rules](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/firestore.rules). Account admission, sign-out and caches are documented in [Authentication & Offline Architecture](Authentication-and-Offline-Architecture).

## Trip lifecycle

Publishing a trip records its owner, store, departure and handoff location. The owner alone can request these transitions:

| Current status | Action | Next status | Business rule |
| --- | --- | --- | --- |
| PUBLISHED | Close to new orders | IN_PROGRESS | Existing accepted orders can still be coordinated. |
| PUBLISHED | Cancel trip | CANCELLED | No PENDING, ACCEPTED or READY_FOR_HANDOFF order may remain. |
| IN_PROGRESS | Complete trip | COMPLETED | The same open-order guard applies. |

Closing removes a trip from discovery and stops new orders. Cancellation is available before the trip starts; the implemented state machine does not cancel an IN_PROGRESS trip. Terminal trips remain readable by ID for order history.

The persisted `openOrderCount` is maintained atomically with order creation and settlement. Cancel and Complete require zero, including when another device places an order between a preliminary read and the final transaction. Legacy trips need the counter migration described in the detailed contract. A trip cancellation does not implicitly cancel or refund every order: settle eligible orders separately, then use the existing trip operation.

Sources: [Trip lifecycle policy](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/app/src/main/java/com/commando/app/model/TripLifecycle.kt) and [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/ORDERS_FIRESTORE.md).

## Order lifecycle and handoff

A requester chooses a published trip, builds the order, reviews its products and commission, then submits it as PENDING. The Commando reviews incoming orders; the requester follows their own order through My Orders and Order Details.

| Current status | Action | Authorized actor | Next status |
| --- | --- | --- | --- |
| PENDING | Accept | Trip owner | ACCEPTED |
| PENDING | Reject | Trip owner | REJECTED |
| PENDING | Cancel | Requester | CANCELLED |
| ACCEPTED | Mark ready | Trip owner | READY_FOR_HANDOFF |
| ACCEPTED | Cancel accepted order | Trip owner | CANCELLED |
| READY_FOR_HANDOFF | Confirm receipt | Requester | DELIVERED |

[![Order status lifecycle](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-order-lifecycle.png)](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-order-lifecycle.svg)

These are the only status edges. REJECTED, CANCELLED and DELIVERED are final. The requester cannot use pending-order cancellation after acceptance, and a ready order cannot be cancelled through the accepted-order path. Actor checks also apply to repeated operations and conflict reads.

An authorized repeated action whose target is already stored returns the confirmed result without publishing another event or changing counters again. A competing transition is reported with the persisted order. Ready-for-handoff is distinct from delivery: only the requester confirms receipt.

When a payment exists, readiness requires a confirmed payment matching the order. Legacy orders without a payment remain supported; mandatory payment for every handoff is tracked by [#420](https://github.com/Commando-swent/Commando/issues/420).

Sources: [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/ORDERS_FIRESTORE.md) and [Firestore rules](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/firestore.rules).

## Cancellation, refunds and reliability

- Pending-order cancellation belongs to the requester; accepted-order cancellation belongs to the trip owner. Existing handoff restrictions still apply.
- No payment, or a FAILED payment, needs no refund document. Otherwise cancellation requires matching confirmed payment/refund records. PENDING, FAILED, UNCERTAIN or unreadable refund results cannot authorize terminal cancellation.
- Order Details reconciles existing unresolved refunds before retrying. It suppresses duplicate submissions, distinguishes payment/refund read failure from confirmed absence, and clears private results on session changes.
- A recorded refund alone does not cancel the order or publish a cancellation notification. The terminal order transition, required events and counter changes commit together.
- The Commando's accepted-order cancellation is penalty-free only **strictly before 10 minutes** after acceptance. At exactly 10 minutes it is late. Both timestamps come from committed server events.
- After Firestore exhausts its own transaction retries, an ambiguous cancellation write can be recovered with an actor-authorized **read-only transaction**. Persisted cancellation returns success; a competing transition returns its stored outcome; an unchanged order preserves the original failure. Recovery does not replay the write or duplicate events, penalties or counters.

**Current provider boundary:** the default Android payment binding at this revision remains `PaymentRepositoryFirestore`; refund commands from this flow stay disabled until trusted integration is configured. The Stripe payment foundation has merged, but its presence does not prove a deployed payment/refund journey. Trusted Stripe refunds are in [#553](https://github.com/Commando-swent/Commando/pull/553); Android integration is in [#555](https://github.com/Commando-swent/Commando/pull/555). Those open changes and a real sandbox refund must not be described as released functionality.

Sources: [Cancellation grace policy](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/app/src/main/java/com/commando/app/model/OrderCancellation.kt), [Payment and refund contract](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/PAYMENTS_FIRESTORE.md), [Application payment wiring](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/app/src/main/java/com/commando/app/MainActivity.kt) and [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/ORDERS_FIRESTORE.md).

## Fee and handoff negotiation

**Contract and opt-in integration; authoritative production persistence remains a dependency.** Main contains the shared models, offer UI, ViewModel/recovery work and an optional integration seam. The default application does not supply that negotiation integration. [#487](https://github.com/Commando-swent/Commando/issues/487) owns the persistence/security implementation; the following rules describe the agreed repository contract, rather than claiming an active server-enforced production flow.

- Revision zero is the requester's original offer. Subsequent counteroffers increment the revision and alternate the next participant. The owner may directly accept the original offer.
- Only participants can respond to an OPEN offer while the order is PENDING and the trip is PUBLISHED. Blank identities and malformed original offers grant no actions.
- Proposed fees are nonnegative CHF cents. Handoff location is nonblank; time is in the future and not before the trip's scheduled shopping time. Totals must remain representable.
- Acceptance must atomically freeze the terms and persist the accepted order, including its commission. Checkout uses that confirmed order as its sole price source; it does not substitute a local draft fee.
- Revision checks reject stale responses. An operation ID binds actor, revision and exact payload. Recovery reloads confirmed state and reuses that same ID/payload; another account cannot restore the pending operation.

Sources: [Negotiation repository contract](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/app/src/main/java/com/commando/app/data/repository/OrderNegotiationRepository.kt) and [Opt-in negotiation integration](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/app/src/main/java/com/commando/app/ui/orders/OrderNegotiationIntegration.kt).

## Chat, delay notices and meetup proposals

Only the requester and the associated trip owner can read an order's conversation. Ordinary new messages are allowed while the order is ACCEPTED or READY_FOR_HANDOFF. Terminal-order history remains readable. Text is nonblank and at most 1,000 UTF-16 code units; the live window contains the latest 100 messages.

Messages have a stable per-order ID and server timestamp. A lost send acknowledgement is reconciled with the original ID and payload rather than creating a duplicate. Ordinary message text cannot be edited or deleted. The structured meetup response below is a separate allowed update. Session changes prevent late results from appearing in another account.

**Delay notices:** only the Commando can send a structured notice, for 1–240 whole minutes, on an active order and a PUBLISHED or IN_PROGRESS trip. EN/FR rendering uses the structured duration; readable fallback text remains available to older clients.

**Meetup proposals:** the Commando proposes a nonblank location and future time on the same active order/trip conditions. Only the requester can accept or decline a still-pending future proposal. The first response wins and records a server response time; later responses cannot replace it. History remains readable, and accepting a proposal does not rewrite the trip's configured handoff location.

Sources: [Chat and meetup models](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/app/src/main/java/com/commando/app/model/OrderChat.kt), [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/ORDERS_FIRESTORE.md) and [Firestore rules](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/firestore.rules).

## In-app notifications

Supported events are published atomically with their corresponding order writes:

| Committed event | Recipient | Preference category |
| --- | --- | --- |
| ORDER_PLACED | Trip owner | New orders |
| ORDER_ACCEPTED / ORDER_REJECTED | Requester | Order decisions |
| ORDER_READY_FOR_HANDOFF | Requester | Order decisions |
| ORDER_CANCELLED | Requester and trip owner | Order decisions |

Receipt confirmation does not publish an additional supported notification event. Failed, denied or uncommitted transitions publish nothing; refund confirmation alone publishes nothing. Stable event IDs and persisted inbox records prevent duplicate processing.

Each account has its own inbox, read state and preferences. Both categories default to enabled. Preferences are evaluated when a new event is first materialized into that inbox: muted entries remain recorded for deduplication, and enabling a category later does not replay them. Existing entries keep their visibility and read state.

Opening a notification navigates to its full Order Details ID while a persistent read update is attempted. Failed read updates retain retry feedback; success is not assumed. Manual/resume refresh retrieves confirmed history. Order Details supplies the current order state; the notification card is dated event history.

This is an **in-app inbox**, without FCM push or background delivery. Rules and the matching APK must be deployed together according to the existing cutover instructions. Merged code and emulator tests alone do not prove shared-backend readiness or compatibility with obsolete APKs.

Source: [Notification publication, preferences and rollout](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/NOTIFICATIONS.md).

## Ratings and reliability

After DELIVERED, the requester may submit **one immutable rating per order** for its Commando: integer score 1–5 and an optional comment of at most 250 UTF-16 code units. Blank comments become absent; nonblank text is preserved. The repository derives participant IDs and the trip from persisted context and assigns a server timestamp. Another account cannot rate that order, and an existing rating cannot be overwritten.

A rating and its aggregate count/score total are committed atomically. An unrated Commando has no average, rather than a displayed zero-star score.

Reliability is separate from customer stars. It tracks completed orders and late Commando cancellations using trusted lifecycle events. A percentage is exposed only after at least five evaluated commitments. It is the completed share of completed-plus-late-cancelled commitments, rounded to the nearest whole percent; retrying an already committed transition does not count it again.

Sources: [Rating and reliability models](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/app/src/main/java/com/commando/app/model/Rating.kt), [Rating repository](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/app/src/main/java/com/commando/app/data/repository/RatingRepositoryFirestore.kt) and [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/01063df7318292b6727e8f76fdf0a03d3f345d62/ORDERS_FIRESTORE.md).

## Trusted server steps

Some steps must not depend on what a phone writes, so the app calls a Cloud Function (HTTPS callable, with the caller's Firebase ID token) and the function writes the result with the Admin SDK:

- agreed order terms (fee and handoff negotiation), delivery progress, checklist purchases, problem reports and the expiry of unpaid accepted orders;
- Stripe payments, refunds, payout onboarding and payouts. Only the functions hold the Stripe secret key; Stripe confirms payments and refunds through a signed webhook (`stripePaymentWebhook`).

Firestore document triggers on orders, refunds and settlements resolve an open problem report once a receipt, refund or settlement is confirmed.

Sources: [`functions/src/index.js`](https://github.com/Commando-swent/Commando/blob/931a4872/functions/src/index.js), [`functions/README.md`](https://github.com/Commando-swent/Commando/blob/931a4872/functions/README.md) and [`docs/ORDER_PROBLEMS.md`](https://github.com/Commando-swent/Commando/blob/931a4872/docs/ORDER_PROBLEMS.md).

## Maintenance

When a relevant feature merges, verify its actor permissions, lifecycle guards, state ownership, failure/retry behavior and deployment limits against the source. Update this page's audited revision and the detailed contracts it links to. Keep future contracts visibly separate from the default runtime, and link changes to the corresponding tracked task.

Tracked in [#575](https://github.com/Commando-swent/Commando/issues/575).
