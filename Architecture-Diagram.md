# Architecture Diagram

Reviewed **7 December 2026** against [`main` at `203b7bdf`](https://github.com/Commando-swent/Commando/tree/203b7bdf). Each component appears once; each arrow says what the connection uses.

[![Command'o architecture and connections](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-overview.png)](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-overview.svg)

[Open the vector diagram](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-overview.svg)

## What each connection uses

| From | To | What is used |
| --- | --- | --- |
| Composition root | Screens and ViewModels | Navigation routes (`CommandoScreens`) and factories created per signed-in account |
| Screens | ViewModels | Named action callbacks (no navigation controller or repository in a screen) |
| ViewModels | Screens | Read-only `StateFlow<UiState>` collected with the lifecycle |
| ViewModels | Repositories | Suspend functions for actions, `Flow` for live data |
| ViewModels | SessionCache | Last server-confirmed values, kept in memory for the current account only; a write gate that admits writes only for the current session, so the Firestore cache can be purged safely on sign-out |
| Android services | ViewModels | Connectivity as a network hint; a coarse location fix, repeated while the Commando shares a trip; the camera or photo picker for the profile photo |
| Screens | Product images | Coil loads catalogue photos over HTTPS |
| Repositories | Local storage | `SharedPreferences` for search presets; the Firebase SDK's own offline cache; the bundled OpenStreetMap campus image |
| Repositories | Firebase Auth | Firebase Auth SDK: sign-in, sign-out, ID token |
| Repositories | Cloud Firestore | Firestore SDK: transactions, snapshot listeners and server reads (trips, orders, chat, positions, notifications, ratings, photos as blobs) |
| Repositories | Cloud Functions | HTTPS callables carrying the caller's ID token (order terms, delivery progress, payments, refunds, payouts) |
| Screens | Stripe PaymentSheet | The client secret returned by `startStripePayment` |
| Stripe PaymentSheet | Stripe | Stripe Android SDK: the requester confirms the card or TWINT payment |
| Cloud Functions | Stripe | Stripe API with the secret key held as a Functions secret |
| Stripe | Cloud Functions | Signed webhook events (`stripePaymentWebhook`) |
| Cloud Functions | Cloud Firestore | Admin SDK: only trusted code writes agreed terms, delivery progress, confirmed payments and refunds |

`firestore.rules` and the callables both check the Firebase ID token, so only verified `@epfl.ch` accounts can write.

## Where the rest is documented

- Order, trip, cancellation and refund rules, with the order status diagram: [Orders & User Interactions](Orders-and-User-Interactions).
- Sign-in, sessions, caches, offline behaviour and sign-out: [Authentication & Offline Architecture](Authentication-and-Offline-Architecture).
- Firestore schemas and contracts: [`ORDERS_FIRESTORE.md`](https://github.com/Commando-swent/Commando/blob/main/ORDERS_FIRESTORE.md) and [`PAYMENTS_FIRESTORE.md`](https://github.com/Commando-swent/Commando/blob/main/PAYMENTS_FIRESTORE.md).
- Stripe callables and webhook: [`functions/README.md`](https://github.com/Commando-swent/Commando/blob/main/functions/README.md).

## Updating the diagrams

The [generator](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/diagrams/render_architecture.py) draws this diagram and the order status diagram, as PNG and SVG:

```sh
python3 -m pip install Pillow
python3 diagrams/render_architecture.py
```

Update the revision and date in the generator, regenerate, and check the images before pushing.

Diagrams and text written with Claude Code and checked against the revision above. Tracked in [#527](https://github.com/Commando-swent/Commando/issues/527).
