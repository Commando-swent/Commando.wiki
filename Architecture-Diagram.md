# Architecture Diagram

Reviewed **18 December 2026** against [`main` at `cf90fe6d`](https://github.com/Commando-swent/Commando/tree/cf90fe6d). The diagram shows the app's MVVM layers, the services they use, and what each connection carries.

[![Command'o MVVM architecture and connections](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-overview.png)](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-overview.svg)

[Open the vector diagram](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/images/commando-architecture-overview.svg)

## Layers

- **View** (`ui/…` screens, `ui/navigation`, `ui/components`, `ui/theme`): Compose screens render state and report user actions. `CommandoApp` owns navigation and creates ViewModels with the signed-in account's repositories.
- **ViewModel** (`ui/…/*ViewModel.kt`): one per screen flow. Each validates input, calls repositories and exposes a read-only `StateFlow<UiState>`. Session state and the order carts are shared by several screens, so they live in session-scoped ViewModels.
- **Model** (`data/`, `model/`): a repository interface per feature, its Firestore or Cloud Functions implementation, and a fake for tests; local sources (session cache, `SharedPreferences`, device location, connectivity); and plain Kotlin data classes. There is no separate domain layer.

The feature boxes cover every feature on `main`: account and profile (sign-in, email verification, public name, photo, usual delivery spot, ratings), trips (single and multi-store publishing, discovery, saved searches, earnings), catalogue (search, categories, favourites, carts), orders (checkout, negotiation, replacements, cancellation, history), shopping (checklist, item outcomes, receipts, problem reports), handoff (arrival, delivery progress, closing), chat and in-app notifications, maps (campus map, position sharing, tracking) and payments (Stripe checkout, refunds, payouts).

The [campus map](https://github.com/Commando-swent/Commando/blob/cf90fe6d/app/src/main/java/com/commando/app/ui/map/CampusRoute.kt#L136-L161) loads a bundled walking graph and computes routes locally. The map and directions work offline. Live position updates require connectivity.

## What the connections add

| Connection | What it carries |
| --- | --- |
| View ↔ ViewModel | Screens receive state and named callbacks only; they hold no repository or navigation controller. |
| ViewModel ↔ Model | Suspend functions return a result type for one-off actions; `Flow` delivers live data from Firestore snapshot listeners, location and connectivity. The session cache stores server-confirmed values in memory for synchronous reads. |
| View → Android services | Credential Manager handles Google sign-in. The camera and photo picker return results through the Activity Result API. Stripe Connect onboarding opens in the browser. |
| Model → Firestore or Cloud Functions | The Firestore SDK reads and writes what the security rules let a participant change. Steps that need [trusted code](Orders-and-User-Interactions#trusted-server-steps) go through HTTPS callables. |
| Firestore → repositories | Snapshot listeners deliver live updates for order chat and shared positions. Repositories expose those updates as flows. |
| View ↔ Stripe PaymentSheet → Stripe | A callable returns the client secret; the PaymentSheet confirms the card or TWINT payment with Stripe directly. PaymentSheet returns the result to the app, and the checkout ViewModel checks the status with the server. |
| Firestore → Cloud Functions (triggers) | Delivery triggers a payout eligibility check. Changes to orders, refunds or settlements can resolve a problem report and release a held payout. |
| Cloud Functions ↔ Stripe and Firestore | Only Cloud Functions hold the Stripe secret key. Stripe confirms through a signed webhook, and Cloud Functions write the result with the Admin SDK. |

## More detail

- Trip and order lifecycles, the order status diagram, cancellation, refunds and trusted server steps: [Orders & User Interactions](Orders-and-User-Interactions).
- Sign-in, session cache, offline writes, sign-out and security rules: [Authentication & Offline Architecture](Authentication-and-Offline-Architecture).
- Firestore data contracts: [`ORDERS_FIRESTORE.md`](https://github.com/Commando-swent/Commando/blob/main/ORDERS_FIRESTORE.md), [`PAYMENTS_FIRESTORE.md`](https://github.com/Commando-swent/Commando/blob/main/PAYMENTS_FIRESTORE.md), [`NOTIFICATIONS.md`](https://github.com/Commando-swent/Commando/blob/main/NOTIFICATIONS.md), [`LIVE_POSITIONS.md`](https://github.com/Commando-swent/Commando/blob/main/LIVE_POSITIONS.md).
- Callables, the webhook and their tests: [`functions/README.md`](https://github.com/Commando-swent/Commando/blob/main/functions/README.md).
- Location and the campus map: [`DEVICE_LOCATION.md`](https://github.com/Commando-swent/Commando/blob/main/DEVICE_LOCATION.md), [`CAMPUS_MAP.md`](https://github.com/Commando-swent/Commando/blob/main/CAMPUS_MAP.md).

## Updating the diagram

The [generator](https://raw.githubusercontent.com/wiki/Commando-swent/Commando/diagrams/render_architecture.py) draws this diagram and the order status diagram, as PNG and SVG:

```sh
python3 -m pip install Pillow
python3 diagrams/render_architecture.py
```

Update the revision and date in the generator, regenerate, and check the images before pushing. Add a feature to an existing box rather than adding a box per feature.

Diagram and text written with Claude Code and updated with OpenAI Codex against the revision above. Tracked in [#527](https://github.com/Commando-swent/Commando/issues/527), [#608](https://github.com/Commando-swent/Commando/issues/608) [#662](https://github.com/Commando-swent/Commando/issues/662) and [#830](https://github.com/Commando-swent/Commando/issues/830).
