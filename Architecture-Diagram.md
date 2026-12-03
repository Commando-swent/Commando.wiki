# Architecture Diagram

Reviewed **1 December 2026**, against [`main` at `1ed1cd97`](https://github.com/Commando-swent/Commando/tree/1ed1cd97161b2c1682a0a63095867b073e43ab53). This page describes the implemented runtime at that revision; pending negotiation integration is identified separately.

## Application architecture

[![Command'o application architecture](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-overview.png)](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-overview.svg)

[Open the vector diagram](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-overview.svg) · [Download PNG](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-overview.png)

- **View:** Compose screens render state and pass user actions through callbacks. Each feature's ViewModel exposes read-only `StateFlow` presentation state.
- **Presentation:** ViewModels coordinate actions, lifecycle collection, session checks and confirmed-data recovery. They depend on repository contracts and the Android inputs they need.
- **Data:** Firebase adapters implement the repository contracts. Shared mapping/error helpers and transactions/listeners support the feature repositories. Domain models and typed results are shared across layers.
- **Composition:** `MainActivity` hosts `CommandoApp`; its account-keyed navigation graph and `rememberSessionDependencies` inject the dependencies. Tests can replace the factories with isolated implementations.

## Whole-app architecture by feature

[![Command'o whole-app architecture by feature](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-full.png)](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-full.svg)

[Open the vector diagram](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-full.svg) · [Download PNG](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-full.png)

Reviewed **3 December 2026** against [`main` at `02100946`](https://github.com/Commando-swent/Commando/tree/02100946). Each column follows one feature area from its screens and ViewModels to its repositories, then to the Firestore collections, Cloud Functions and services it uses.

- **Six feature areas:** account and profile; trips, discovery and map; catalogue and orders; negotiation and payments; chat, delays and meetups; notifications and ratings.
- **Backend:** Firebase Authentication (verified `@epfl.ch` accounts), Cloud Firestore with `firestore.rules`, six Stripe Cloud Functions in `europe-west6` and a Stripe sandbox (Connect onboarding, CHF card and TWINT intents).
- **On main today:** Android calls the onboarding functions; checkout still uses `TransactionalPaymentRepository`. The negotiation UI is wired, but its Firestore adapter is #551.
- **Dashed box:** Sprint 9 work that is not on `main` yet. Regenerate this diagram once it is merged.

## Runtime modules

Names below refer to the audited revision. The table groups related classes rather than reproducing every screen or ViewModel.

| Area | Presentation and coordination | Data boundary / implementation |
| --- | --- | --- |
| Authentication and session | `AuthViewModel`, `SessionViewModel`, `SessionOrderViewModel`, `SessionGuard`; Google credential helper | `AuthRepository` / `AuthRepositoryFirebase`, Firebase Authentication |
| Profile | `ProfileViewModel`, `PublicNameViewModel`, `PublicNameWritesViewModel` | `ProfilePhotoRepositoryFirestore`, `PublicProfileRepositoryFirestore`; Firestore `profilePhotos` and `publicProfiles` |
| Trips, discovery and map | `HomeViewModel`, `AvailableTripsViewModel`, `TripMapViewModel`, `LiveMapViewModel`, `CreateTripViewModel`, `TripDetailsViewModel`, `MyTripsViewModel`, `TripEarningsViewModel` | `TripRepositoryFirestore`; Android `DeviceLocationProvider`; `SavedTripSearchRepositoryLocal` for per-account presets |
| Position sharing and tracking | `PositionSharingViewModel`, `OrderTrackingViewModel` | `CommandoPositionRepositoryFirestore`, plus order/trip repositories for participant and trip context |
| Catalogue and orders | `CatalogueViewModel`, `ReviewOrderViewModel`, `MyOrdersViewModel`, `IncomingOrdersViewModel`, `OrderDetailsViewModel`, `ShoppingChecklistViewModel` | Product, order and shopping-checklist repositories; product images use Coil and stored image URLs |
| Chat, delays and meetups | `OrderChatViewModel`, chat routes and `MeetupActions` | `OrderChatRepositoryFirestore`; order/trip context; messages under `orders/{orderId}/messages` |
| Checkout and refunds | `CheckoutViewModel`, checkout route, order-details payment/refund state | `PaymentRepositoryFirestore` delegates to `TransactionalPaymentRepository`; Firestore payment/refund records |
| Notifications and ratings | `NotificationsViewModel`, `TripRatingViewModel`, order-details rating actions | Notification and rating Firestore repositories; order events, per-user inbox/preferences, ratings and summaries |

### Session and offline boundaries

- The authenticated graph is keyed by account. Session-bound repository identity and `SessionGuard` prevent late results from a previous account reaching the new session.
- `SessionCache` holds **server-confirmed values in memory**, with their confirmation time. It is cleared on sign-out/session closure, survives rotation through its holder, and does not survive process death. This is separate from Firebase SDK disk persistence.
- `ConnectivityMonitor` is a device-network hint. It cannot prove that a write committed or that cached authorization is still valid. Features reconcile against server-confirmed data before enabling the relevant mutations.
- `SavedTripSearchRepositoryLocal` stores account-scoped presets in `SharedPreferences`. Android owns the installation's persisted language choice.
- `AndroidDeviceLocationProvider` obtains an approximate, one-shot fix through Android's network location provider after a user-triggered permission flow. Position sharing and order tracking use their separate repository/lifecycle policies.

### Current implementation boundaries

**Payments:** the current transaction backend **simulates payment/refund settlement** and stores the resulting records in Firestore. The checkout UI and transaction policies do not establish a connection to an external card or TWINT payment processor.

**Negotiation:** `OrderNegotiation`, `OrderTerms`, the repository contract, pending-operation representation and offer panel/editor are already present. The complete runtime journey is still being integrated: action ViewModel [PR #519](https://github.com/Commando-swent/Commando/pull/519), session/connectivity recovery [#503](https://github.com/Commando-swent/Commando/issues/503), and navigation/checkout wiring [#504](https://github.com/Commando-swent/Commando/issues/504). The persistence/security adapter is coordinated through [#487](https://github.com/Commando-swent/Commando/issues/487). These pending pieces are not shown as an active runtime feature.

## Order status lifecycle

[![Command'o order status lifecycle](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-order-lifecycle.png)](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-order-lifecycle.svg)

[Open the vector diagram](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-order-lifecycle.svg)

| From | To | Authorized actor |
| --- | --- | --- |
| `PENDING` | `ACCEPTED` | Trip owner |
| `PENDING` | `REJECTED` | Trip owner |
| `PENDING` | `CANCELLED` | Requester |
| `ACCEPTED` | `READY_FOR_HANDOFF` | Trip owner |
| `ACCEPTED` | `CANCELLED` | Trip owner |
| `READY_FOR_HANDOFF` | `DELIVERED` | Requester |

These arrows summarize status transitions, not every eligibility condition. The repository and Firestore rules also enforce persisted participant identity, trip state, revisions and payment/refund constraints. Cancelling a paid accepted order requires a confirmed refund. `REJECTED`, `CANCELLED` and `DELIVERED` are final; order history remains readable to authorized participants. Payment and refund statuses are separate state machines.

## Payment and refund status

[![Command'o payment and refund status](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-payment-refund.png)](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-payment-refund.svg)

[Open the vector diagram](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-payment-refund.svg)

Both records use the order ID (`payments/{orderId}`, `refunds/{orderId}`) and the same four statuses. The app simulates settlement, so it only writes `CONFIRMED` or `FAILED`; `PENDING` and `UNCERTAIN` (dashed) are reserved for a trusted backend or provider and are reconciled, never replayed.

| Work | State on 1 December 2026 |
| --- | --- |
| Simulated payment, payment rules, checkout in Order Details | Merged ([#522](https://github.com/Commando-swent/Commando/pull/522)) |
| A confirmed payment unlocks `READY_FOR_HANDOFF` when a payment exists | Merged; requiring a payment for every order is [#420](https://github.com/Commando-swent/Commando/issues/420) |
| Only a confirmed refund authorizes cancelling a paid order | Merged ([#508](https://github.com/Commando-swent/Commando/pull/508)) |
| Recover a lost cancellation reply by re-reading the order | Open PR [#514](https://github.com/Commando-swent/Commando/pull/514) |
| CHF payment provider | Planned ([#484](https://github.com/Commando-swent/Commando/issues/484)) |
| Trusted refund backend and provider refund outcomes | Planned ([#505](https://github.com/Commando-swent/Commando/issues/505), [#506](https://github.com/Commando-swent/Commando/issues/506), [#507](https://github.com/Commando-swent/Commando/issues/507)) |

Refund requests from Order Details stay disabled (`supportsRefundRequests = false`) until the trusted backend from #505 exists. See [`PAYMENTS_FIRESTORE.md`](https://github.com/Commando-swent/Commando/blob/main/PAYMENTS_FIRESTORE.md) for the full contract.

## Source references and maintenance

The main composition and policies were checked in:

- [`MainActivity.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/MainActivity.kt), [`CommandoApp.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/ui/navigation/CommandoApp.kt) and [`SessionDependencies.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/ui/navigation/SessionDependencies.kt).
- [`SessionCache.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/data/cache/SessionCache.kt), [`ConnectivityMonitor.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/data/connectivity/ConnectivityMonitor.kt) and [`AndroidDeviceLocationProvider.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/data/location/AndroidDeviceLocationProvider.kt).
- [`OrderChatViewModel.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/ui/chat/OrderChatViewModel.kt), [`OrdersRoutes.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/ui/navigation/OrdersRoutes.kt) and [`TransactionalPaymentRepository.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/data/repository/TransactionalPaymentRepository.kt).
- [`Order.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/model/Order.kt), [`OrderRepository.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/data/repository/OrderRepository.kt), [`OrderDetailsViewModel.kt`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/app/src/main/java/com/commando/app/ui/orders/OrderDetailsViewModel.kt) and [`firestore.rules`](https://github.com/Commando-swent/Commando/blob/1ed1cd97161b2c1682a0a63095867b073e43ab53/firestore.rules).

The PNG exports retain the existing wiki image paths. SVG exports can be zoomed without losing text clarity. The [editable generator](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/diagrams/render_architecture.py) produces the four diagrams in both formats:

```sh
python3 -m pip install Pillow
python3 diagrams/render_architecture.py
```

When updating the architecture, review the runtime wiring, update the generator's revision/date and content, regenerate the diagrams, and inspect the images before publishing. The PNG renderer uses Arial or DejaVu Sans.

Documentation and diagrams updated with OpenAI Codex and Claude assistance and checked against the source revision linked above. Tracked in [#527](https://github.com/Commando-swent/Commando/issues/527).
