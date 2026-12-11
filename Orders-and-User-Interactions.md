# Orders & User Interactions

Checked on **11 December 2026** against the [M3 Android revision](https://github.com/Commando-swent/Commando/tree/980880e9). For the shared backend and Stripe cutover, see [M3 deployment status](#m3-deployment-status).

## Roles and shared rules

- The **Commando** owns a shopping trip. The **requester** places an order on somebody else's trip. A person can use either role on different trips; changing the app's mode does not grant ownership of another user's data.
- Trusted participant identities come from the stored order and trip and the authenticated session, rather than caller-supplied IDs.
- Amounts use integer CHF cents. An order contains 1–5 distinct products, with positive integer quantities; quantities do not count towards the distinct-product limit.
- New orders require a PUBLISHED trip with a future departure. Self-orders are forbidden. Stored history remains available according to participant permissions.
- Status changes use authoritative repository operations and Firestore rules. A stale screen cannot authorize a forbidden transition. Conflicts return the stored outcome rather than overwriting another device's action.

Detailed rules: [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/980880e9/ORDERS_FIRESTORE.md) and [Firestore rules](https://github.com/Commando-swent/Commando/blob/980880e9/firestore.rules). Account admission, sign-out and caches are documented in [Authentication & Offline Architecture](Authentication-and-Offline-Architecture).

## Trip lifecycle

Publishing a trip records its owner, store, departure and handoff location. The owner alone can request these transitions:

| Current status | Action | Next status | Business rule |
| --- | --- | --- | --- |
| PUBLISHED | Close to new orders | IN_PROGRESS | Existing accepted orders can still be coordinated. |
| PUBLISHED | Cancel trip | CANCELLED | No PENDING, ACCEPTED or READY_FOR_HANDOFF order may remain. |
| IN_PROGRESS | Complete trip | COMPLETED | The same open-order guard applies. |

Closing removes a trip from discovery and stops new orders. Cancellation is available before the trip starts; the implemented state machine does not cancel an IN_PROGRESS trip. Terminal trips remain readable by ID for order history.

The persisted `openOrderCount` is maintained atomically with order creation and settlement. Cancel and Complete require zero, including when another device places an order between a preliminary read and the final transaction. Legacy trips need the counter migration described in the detailed contract. A trip cancellation does not implicitly cancel or refund every order: settle eligible orders separately, then use the existing trip operation.

Sources: [Trip lifecycle policy](https://github.com/Commando-swent/Commando/blob/980880e9/app/src/main/java/com/commando/app/model/TripLifecycle.kt) and [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/980880e9/ORDERS_FIRESTORE.md).

## Order lifecycle and handoff

A requester chooses a published trip, builds the order, reviews its products and commission, then submits it as PENDING. The Commando reviews incoming orders; the requester follows their own order through My Orders and Order Details.

| Current status | Action | Authorized actor | Next status |
| --- | --- | --- | --- |
| PENDING | Accept | Trip owner | ACCEPTED |
| PENDING | Reject | Trip owner | REJECTED |
| PENDING | Cancel | Requester | CANCELLED |
| ACCEPTED | Mark ready | Trip owner | READY_FOR_HANDOFF |
| ACCEPTED | Cancel accepted order | Trip owner | CANCELLED |
| ACCEPTED | Close a definitively unpaid order after its deadline | Trip owner | CANCELLED (expired unpaid) |
| READY_FOR_HANDOFF | Confirm receipt | Requester | DELIVERED |

[![Order status lifecycle](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-order-lifecycle.png)](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-order-lifecycle.svg)

REJECTED, CANCELLED and DELIVERED are final. The requester cannot use pending-order cancellation after acceptance, and a ready order cannot be cancelled through the accepted-order path. Actor checks also apply to repeated operations and conflict reads.

An authorized repeated action whose target is already stored returns the confirmed result without publishing another event or changing counters again. A competing transition is reported with the persisted order. Ready-for-handoff is distinct from delivery: only the requester confirms receipt.

For negotiated Stripe orders, marking an order ready requires a confirmed payment and a confirmed final settlement. Legacy orders follow the compatibility rules in the payment contract.

Sources: [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/980880e9/ORDERS_FIRESTORE.md) and [Firestore rules](https://github.com/Commando-swent/Commando/blob/980880e9/firestore.rules).

## Cancellation, refunds and reliability

- Pending-order cancellation belongs to the requester; accepted-order cancellation belongs to the trip owner. Existing handoff restrictions still apply.
- No payment, or a FAILED payment, needs no refund document. Otherwise cancellation requires matching confirmed payment/refund records. PENDING, FAILED, UNCERTAIN or unreadable refund results cannot authorize terminal cancellation.
- Order Details reconciles existing unresolved refunds before retrying. It suppresses duplicate submissions, distinguishes payment/refund read failure from confirmed absence, and clears private results on session changes.
- A recorded refund alone does not cancel the order or publish a cancellation notification. The terminal order transition, required events and counter changes commit together.
- The Commando's accepted-order cancellation is penalty-free only **strictly before 10 minutes** after acceptance. At exactly 10 minutes it is late. Both timestamps come from committed server events.
- After Firestore exhausts its own transaction retries, an ambiguous cancellation write can be recovered with an actor-authorized **read-only transaction**. Persisted cancellation returns success; a competing transition returns its stored outcome; an unchanged order preserves the original failure. Recovery does not replay the write or duplicate events, penalties or counters.

The M3 Android build uses `StripeCheckoutPaymentRepository`. Checkout starts a payment for the frozen agreed total and presents the available card or TWINT methods. A verified Stripe success webhook confirms payment. Refresh reconciles an interrupted attempt against the original reservation. The backend also reconciles refunds before cancellation can complete. If a partial refund was already confirmed at handoff, cancellation can refund only the remaining captured amount.

See the [checkout and refund contract](https://github.com/Commando-swent/Commando/blob/980880e9/PAYMENTS_FIRESTORE.md#negotiated-stripe-checkout-and-handoff-486) and [M3 deployment status](#m3-deployment-status).

Sources: [Cancellation grace policy](https://github.com/Commando-swent/Commando/blob/980880e9/app/src/main/java/com/commando/app/model/OrderCancellation.kt), [Payment and refund contract](https://github.com/Commando-swent/Commando/blob/980880e9/PAYMENTS_FIRESTORE.md), [Application payment wiring](https://github.com/Commando-swent/Commando/blob/980880e9/app/src/main/java/com/commando/app/MainActivity.kt) and [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/980880e9/ORDERS_FIRESTORE.md).

## Fee and handoff negotiation

M3 persists offers and responses through Cloud Functions. Both participants can read the current offer. The server validates the actor and revision and commits acceptance with the order, the frozen terms and its decision event.

- Revision zero is the requester's original offer. Subsequent counteroffers increment the revision and alternate the next participant. The owner may directly accept the original offer.
- Only participants can respond to an OPEN offer while the order is PENDING and the trip is PUBLISHED. Blank identities and malformed original offers grant no actions.
- Proposed fees are nonnegative CHF cents. Handoff location is nonblank; time is in the future and not before the trip's scheduled shopping time. Totals must remain representable.
- Acceptance must atomically freeze the terms and persist the accepted order, including its commission. Checkout uses that confirmed order as its sole price source; it does not substitute a local draft fee.
- Revision checks reject stale responses. An operation ID binds actor, revision and exact payload. Recovery reloads confirmed state and reuses that same ID/payload; another account cannot restore the pending operation.

Sources: [Offer and acceptance contract](https://github.com/Commando-swent/Commando/blob/980880e9/ORDERS_FIRESTORE.md#versioned-negotiation-and-frozen-terms-550-c1) and [Android integration](https://github.com/Commando-swent/Commando/pull/590).

## Unpaid order expiry

Mutual acceptance starts a **30-minute payment window**, recorded as `paymentDueAt` by the server. Checkout stops offering new payment attempts when the deadline passes. Order Details shows the deadline and prompts for a refresh if payment status needs checking. After the deadline, the Commando can close a definitively unpaid order. An unresolved payment must be reconciled first.

Closing marks the order as expired unpaid, releases trip capacity and sends the requester an in-app notification. It carries no reliability penalty. Historical orders with no stored deadline do not expire through this flow. Enforcing deadlines for all new acceptances depends on enabling the Stripe cutover.

Source: [Payment deadline contract](https://github.com/Commando-swent/Commando/blob/980880e9/ORDERS_FIRESTORE.md#payment-deadline-603).

## Replacements and skipped items

At order review the requester can choose **Skip it** or **Ask me first** for each item and can supply a private reference photo. For an unavailable item, the Commando confirms a skip or, for an **Ask me first** item, sends a replacement online with a photo, name and unit price at or below the original paid unit price.

The requester gets an in-app notification that opens Order Details. They have **five minutes** from the proposal to accept or decline. A pending proposal cannot be ticked as purchased. An accepted replacement appears as its own shopping row. A declined or expired proposal is skipped. Participant-only reads protect the photos and the stored decision.

Sources: [Replacement flow](https://github.com/Commando-swent/Commando/issues/490), [Shopping checklist integration](https://github.com/Commando-swent/Commando/pull/685) and [Replacement notifications](https://github.com/Commando-swent/Commando/blob/980880e9/NOTIFICATIONS.md#replacement-proposals--656).

## Receipts and final settlement

The Commando can attach or replace a receipt photo on the selected order while it is accepted or ready for handoff. Both participants can view it after delivery. The photo shows the complete receipt as uploaded. Crop unrelated purchases before attaching it.

For a paid Stripe order, the backend computes the final amount from the frozen agreement and the shopping outcomes. A pending replacement blocks settlement. Accepted replacements use their agreed prices and skipped items are excluded. If the final amount is below the captured amount, the difference is refunded. Order Details shows settlement status and the final amount once confirmed. The requester gets an inbox event when the amount is frozen and another when a positive difference refund is confirmed.

Sources: [Receipt and settlement contract](https://github.com/Commando-swent/Commando/blob/980880e9/docs/receipts.md) and [Stripe handoff contract](https://github.com/Commando-swent/Commando/blob/980880e9/PAYMENTS_FIRESTORE.md#negotiated-stripe-checkout-and-handoff-486).

## Chat, delay notices and meetup proposals

Only the requester and the associated trip owner can read an order's conversation. Ordinary new messages are allowed while the order is ACCEPTED or READY_FOR_HANDOFF. Terminal-order history remains readable. Text is nonblank and at most 1,000 UTF-16 code units; the live window contains the latest 100 messages.

Messages have a stable per-order ID and server timestamp. A lost send acknowledgement is reconciled with the original ID and payload rather than creating a duplicate. Ordinary message text cannot be edited or deleted. The structured meetup response below is a separate allowed update. Session changes prevent late results from appearing in another account.

**Delay notices:** only the Commando can send a structured notice, for 1–240 whole minutes, on an active order and a PUBLISHED or IN_PROGRESS trip. EN/FR rendering uses the structured duration; readable fallback text remains available to older clients.

**Meetup proposals:** the Commando proposes a nonblank location and future time on the same active order/trip conditions. Only the requester can accept or decline a still-pending future proposal. The first response wins and records a server response time; later responses cannot replace it. History remains readable, and accepting a proposal does not rewrite the trip's configured handoff location.

Sources: [Chat and meetup models](https://github.com/Commando-swent/Commando/blob/980880e9/app/src/main/java/com/commando/app/model/OrderChat.kt), [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/980880e9/ORDERS_FIRESTORE.md) and [Firestore rules](https://github.com/Commando-swent/Commando/blob/980880e9/firestore.rules).

## In-app notifications

Common inbox events are listed below. The event commits with the state change that triggers it.

| Committed event | Recipient | Preference category |
| --- | --- | --- |
| ORDER_PLACED | Trip owner | New orders |
| ORDER_ACCEPTED / ORDER_REJECTED | Requester | Order decisions |
| ORDER_READY_FOR_HANDOFF | Requester | Order decisions |
| ORDER_CANCELLED | Requester and trip owner | Order decisions |
| ORDER_EXPIRED | Requester | Order decisions |
| REPLACEMENT_PROPOSED | Requester | Order decisions |
| ORDER_FINAL_AMOUNT / ORDER_PARTIAL_REFUND | Requester | Order decisions |

Receipt confirmation itself has no separate inbox event. The partial-refund event belongs to final settlement. Stable event IDs and persisted inbox records prevent duplicate processing.

Each account has its own inbox, read state and preferences. Both categories default to enabled. Preferences are evaluated when a new event is first materialized into that inbox: muted entries remain recorded for deduplication, and enabling a category later does not replay them. Existing entries keep their visibility and read state.

Opening a notification navigates to its full Order Details ID while a persistent read update is attempted. Failed read updates retain retry feedback; success is not assumed. Manual/resume refresh retrieves confirmed history. Order Details supplies the current order state; the notification card is dated event history.

This is an **in-app inbox**, without FCM push or background delivery. Rules and the matching APK must be deployed together according to the existing cutover instructions. Merged code and emulator tests alone do not prove shared-backend readiness or compatibility with obsolete APKs.

Source: [Notification publication, preferences and rollout](https://github.com/Commando-swent/Commando/blob/980880e9/NOTIFICATIONS.md).

## Ratings and reliability

After DELIVERED, the requester may submit **one immutable rating per order** for its Commando: integer score 1–5 and an optional comment of at most 250 UTF-16 code units. Blank comments become absent; nonblank text is preserved. The repository derives participant IDs and the trip from persisted context and assigns a server timestamp. Another account cannot rate that order, and an existing rating cannot be overwritten.

A rating and its aggregate count/score total are committed atomically. An unrated Commando has no average, rather than a displayed zero-star score.

Reliability is separate from customer stars. It tracks completed orders and late Commando cancellations using trusted lifecycle events. A percentage is exposed only after at least five evaluated commitments. It is the completed share of completed-plus-late-cancelled commitments, rounded to the nearest whole percent; retrying an already committed transition does not count it again.

Sources: [Rating and reliability models](https://github.com/Commando-swent/Commando/blob/980880e9/app/src/main/java/com/commando/app/model/Rating.kt), [Rating repository](https://github.com/Commando-swent/Commando/blob/980880e9/app/src/main/java/com/commando/app/data/repository/ratings/RatingRepositoryFirestore.kt) and [Order persistence and lifecycle contract](https://github.com/Commando-swent/Commando/blob/980880e9/ORDERS_FIRESTORE.md).

## Trusted server steps

Some steps must not depend on what a phone writes, so the app calls a Cloud Function (HTTPS callable, with the caller's Firebase ID token) and the function writes the result with the Admin SDK:

- agreed order terms (fee and handoff negotiation), delivery progress, checklist purchases, problem reports and the expiry of unpaid accepted orders;
- Stripe payments, refunds, payout onboarding and payouts. Only the functions hold the Stripe secret key; Stripe confirms payments and refunds through a signed webhook (`stripePaymentWebhook`).

Firestore document triggers on orders, refunds and settlements resolve an open problem report once a receipt, refund or settlement is confirmed.

Sources: [`functions/src/index.js`](https://github.com/Commando-swent/Commando/blob/980880e9/functions/src/index.js), [`functions/README.md`](https://github.com/Commando-swent/Commando/blob/980880e9/functions/README.md) and [`docs/ORDER_PROBLEMS.md`](https://github.com/Commando-swent/Commando/blob/980880e9/docs/ORDER_PROBLEMS.md).

## M3 deployment status

[Deployment issue #686](https://github.com/Commando-swent/Commando/issues/686) records the **10 December** deployment of Firestore rules and Cloud Functions to the shared Firebase project from [`fbb47ca5`](https://github.com/Commando-swent/Commando/commit/fbb47ca58f1c99b7b511ec17145a2ab0761f5f4b). The deployment kept the existing Stripe configuration and left the mandatory Stripe cutover disabled. Integrated Android and Stripe sandbox validation was tracked separately. The [M3 APK](Releases#m3) uses `980880e9`. Backend compatibility for changes after the deployed revision needs its own verification.

## Maintenance

When a relevant feature merges, verify its actor permissions, lifecycle guards, state ownership, failure/retry behavior and deployment limits against the source. Update this page's audited revision and the detailed contracts it links to. Keep future contracts visibly separate from the default runtime, and link changes to the corresponding tracked task.

Tracked in [#575](https://github.com/Commando-swent/Commando/issues/575).

AI assistance: OpenAI Codex updated this page against the M3 revision and deployment record.
