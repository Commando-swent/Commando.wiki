# Architecture Diagram

The following diagram shows the high-level architecture of the Commando application, updated for Sprint 5.

<p align="center">
  <img
    src="images/commando-architecture-overview.png"
    alt="Commando Architecture"
    width="1000"
  />
</p>

## Sprint 5 Architecture Traceability

| Issue | Architecture change | Status |
| --- | --- | --- |
| [#191](https://github.com/Commando-swent/Commando/issues/191) | Shared trip-search criteria and filtered feed ([#238](https://github.com/Commando-swent/Commando/issues/238), [#239](https://github.com/Commando-swent/Commando/issues/239)); filter controls and saved searches ([#240](https://github.com/Commando-swent/Commando/issues/240)–[#243](https://github.com/Commando-swent/Commando/issues/243)) | Partially implemented |
| [#231](https://github.com/Commando-swent/Commando/issues/231) | Catalogue categories and per-user favourites | Planned |
| [#232](https://github.com/Commando-swent/Commando/issues/232) | Atomic pending-order editing | Planned |
| [#233](https://github.com/Commando-swent/Commando/issues/233) | Trip completion lifecycle and earnings | Planned |
| [#234](https://github.com/Commando-swent/Commando/issues/234) | Rating repository, rating dialog and average rating | Planned |
| [#235](https://github.com/Commando-swent/Commando/issues/235) | Device position and nearby trips | Implemented on `main`; tracking issue remains open |
| [#236](https://github.com/Commando-swent/Commando/issues/236) | Notification inbox, preferences and lifecycle-event extensions | Foundation implemented; extensions planned |
| [#247](https://github.com/Commando-swent/Commando/issues/247) | Welcome screen and authentication navigation | Implemented |

[#250](https://github.com/Commando-swent/Commando/issues/250) changes the presentation of existing order totals and does not introduce a new architectural component.

## Order Status Lifecycle

<p align="center">
  <img
    src="images/commando-order-lifecycle.png"
    alt="Commando Order Status Lifecycle"
    width="800"
  />
</p>
