"""Render the wiki diagrams as editable SVG and PNG (requires Pillow).

Run from the wiki checkout: python3 diagrams/render_architecture.py
AI assistance: OpenAI Codex. Content audited against main at the revision below.
"""
from html import escape
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "1ed1cd97161b2c1682a0a63095867b073e43ab53"
REVIEW_DATE = "1 December 2026"
INK = "#17243a"
MUTED = "#53647a"
BLUE = "#2563a6"


def font(size, bold=False):
    names = (["/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold else
             ["/System/Library/Fonts/Supplemental/Arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"])
    for name in names:
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    raise RuntimeError("Install Arial or DejaVu Sans to render the PNG export")


class Diagram:
    def __init__(self, height, title, description, width=1600, revision=None, reviewed=None):
        self.width, self.height = width, height
        self.image = Image.new("RGB", (self.width, height), "#f7f9fc")
        self.draw = ImageDraw.Draw(self.image)
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',
                    f'<title>{escape(title)}</title><desc>{escape(description)}</desc>',
                    f'<rect width="{width}" height="{height}" fill="#f7f9fc"/>']
        self.text(48, 34, title, 36, True)
        self.text(48, 85, f"Runtime on main {(revision or COMMIT)[:8]}  |  Reviewed {reviewed or REVIEW_DATE}", 19, color=MUTED)

    def text(self, x, y, text, size=21, bold=False, color=INK, center=False):
        f = font(size, bold)
        if center:
            x -= self.draw.textlength(text, font=f) / 2
        # A top anchor makes the SVG baseline and PNG placement consistent.
        self.draw.text((x, y), text, font=f, fill=color, anchor="lt")
        self.svg.append(f'<text x="{x:.1f}" y="{y + size * .84:.1f}" font-family="Arial,DejaVu Sans,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(text)}</text>')

    def box(self, x, y, w, h, title, lines, fill, stroke=BLUE, dashed=False, body=21):
        self.draw.rounded_rectangle((x, y, x+w, y+h), radius=16, fill=fill, outline=None if dashed else stroke, width=2)
        dash = ' stroke-dasharray="9 7"' if dashed else ''
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{fill}" stroke="{stroke}" stroke-width="2"{dash}/>')
        if dashed:
            # Add the same dashed boundary to the raster export.
            for start in range(x+18, x+w-18, 16):
                self.draw.line((start, y, min(start+9, x+w-18), y), fill=stroke, width=3)
                self.draw.line((start, y+h, min(start+9, x+w-18), y+h), fill=stroke, width=3)
            for start in range(y+18, y+h-18, 16):
                self.draw.line((x, start, x, min(start+9, y+h-18)), fill=stroke, width=3)
                self.draw.line((x+w, start, x+w, min(start+9, y+h-18)), fill=stroke, width=3)
        title_size = 25
        while self.draw.textlength(title, font=font(title_size, True)) > w-48:
            title_size -= 1
        self.text(x+24, y+19, title, title_size, True)
        for i, line in enumerate(lines):
            if self.draw.textlength(line, font=font(body)) > w-48:
                raise ValueError(f"Text exceeds box: {line}")
            self.text(x+24, y+57+i*28, line, body)

    def arrow(self, points, label=None, color=MUTED, label_at=None):
        self.draw.line(points, fill=color, width=3, joint="curve")
        self.svg.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in points)+f'" fill="none" stroke="{color}" stroke-width="3"/>')
        end, prev = points[-1], points[-2]
        angle = math.atan2(end[1]-prev[1], end[0]-prev[0])
        head = [end] + [(end[0]-14*math.cos(angle+a), end[1]-14*math.sin(angle+a)) for a in (-.45,.45)]
        self.draw.polygon(head, fill=color)
        self.svg.append('<polygon points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in head)+f'" fill="{color}"/>')
        if label:
            x, y = label_at
            half = self.draw.textlength(label, font=font(18)) / 2 + 7
            self.draw.rectangle((x-half, y-3, x+half, y+22), fill="#f7f9fc")
            self.svg.append(f'<rect x="{x-half:.1f}" y="{y-3}" width="{2*half:.1f}" height="25" fill="#f7f9fc"/>')
            self.text(*label_at, label, 18, color=color, center=True)

    def save(self, name):
        target = ROOT / "images" / name
        self.image.save(target.with_suffix(".png"), optimize=True)
        target.with_suffix(".svg").write_text('\n'.join(self.svg)+"\n</svg>\n")


def overview():
    d = Diagram(1450, "Command'o - Application architecture", "MVVM runtime, account-scoped dependencies, Firebase adapters, local cache and pending negotiation integration.")
    d.box(48, 125, 1504, 125, "Composition root and navigation", ["MainActivity  ->  CommandoApp / NavHost  ->  rememberSessionDependencies", "Account-keyed navigation graph; factories inject session-bound repositories and Android services."], "#e7edf6", "#566985")
    d.box(48, 290, 1000, 148, "View - Jetpack Compose screens", ["Authentication & profile  |  Trips, map & earnings", "Catalogue, basket & orders  |  Shopping checklist", "Chat, delays & meetups  |  Checkout  |  Inbox & ratings"], "#e4f0ff")
    d.box(48, 510, 1000, 148, "Presentation - Feature ViewModels", ["Read-only StateFlow<UiState>; user actions, loading and error state", "Session checks, lifecycle collection and confirmed-data recovery", "Auth / Trips / Map / Orders / Chat / Checkout / Notifications / Ratings"], "#fff4ce", "#ad7c13")
    d.box(48, 730, 1000, 125, "Data boundary - Repository interfaces", ["Auth, Trip, Product, Order, Chat, Checklist, Payment, Rating, Notification", "ProfilePhoto, PublicProfile, CommandoPosition and SavedTripSearch"], "#ffead6", "#b9712b")
    d.box(48, 910, 1000, 125, "Firebase implementations", ["AuthRepositoryFirebase and *RepositoryFirestore adapters", "Transactions, snapshot listeners, mapping and shared error handling"], "#ffead6", "#b9712b")
    d.box(48, 1090, 1000, 148, "Firebase services and authorization", ["Firebase Authentication: email/password and Google credentials", "Cloud Firestore: trips, products, orders/messages, events, profiles,", "positions, ratings, payments and refunds; firestore.rules authorizes access."], "#e5f4ed", "#28734f", body=20)
    d.box(1110, 290, 442, 148, "Session identity", ["SessionViewModel / SessionGuard", "Repositories bound to one account", "Late results cannot cross accounts"], "#edf1f8", "#566985", body=20)
    d.box(1110, 510, 442, 148, "Confirmed memory cache", ["SessionCache: per signed-in account", "Server-confirmed values + timestamp", "Closed on sign-out; process-local"], "#edf1f8", "#566985", body=19)
    d.box(1110, 730, 442, 125, "Android inputs", ["ConnectivityMonitor: a network hint", "DeviceLocationProvider: coarse fix"], "#edf1f8", "#566985", body=20)
    d.box(1110, 910, 442, 148, "Local persistence", ["SavedTripSearchRepositoryLocal", "SharedPreferences: account presets", "Android app-language preference"], "#edf1f8", "#566985", body=19)
    d.box(1110, 1090, 442, 148, "Negotiation: not wired yet", ["Contract + offer UI merged (#500, #516)", "Actions: PR #519 (open)", "Recovery #503, navigation #504"], "#fff4e3", "#ba6a18", dashed=True, body=20)
    d.box(48, 1270, 1504, 125, "Shared Kotlin domain models", ["Trip, Order, Product, OrderChat, OrderTerms, Payment, Refund, Rating and OrderNotification", "Models and typed results are shared across presentation and repositories."], "#eef0f5", "#737b8b")
    d.arrow([(548,250),(548,290)], "routes and injected dependencies", label_at=(548,259))
    d.arrow([(1330,250),(1330,290)], "account scope", label_at=(1330,259))
    d.arrow([(310,438),(310,510)], "user actions", label_at=(310,465))
    d.arrow([(820,510),(820,438)], "observe StateFlow", color=BLUE, label_at=(820,465))
    d.arrow([(548,658),(548,730)], "suspend calls and repository flows", label_at=(548,685))
    d.arrow([(548,855),(548,910)], "Firestore implementations", label_at=(548,875))
    d.arrow([(548,1035),(548,1090)], "Firebase SDK: reads, listeners and transactions", label_at=(548,1055))
    d.arrow([(1048,580),(1110,580)], color=BLUE)
    d.arrow([(1110,610),(1048,610)], color=BLUE)
    d.arrow([(1330,438),(1330,510)])
    # Android inputs feed the ViewModels; the local repository implements a data-boundary contract.
    d.arrow([(1110,770),(1079,770),(1079,640),(1048,640)])
    d.arrow([(960,855),(960,885),(1250,885),(1250,910)], "local implementation", label_at=(1105,872))
    d.text(48, 1410, "Solid arrows: calls / dependencies. Blue: observed state or cache exchange. Dashed box: work not yet wired into main.", 18, color=MUTED)
    d.save("commando-architecture-overview")


def lifecycle():
    d = Diagram(850, "Command'o - Order status lifecycle", "Authorized order transitions, including trip-owner cancellation of accepted orders.")
    states = [(48,180,280,"PENDING",False),(470,180,280,"ACCEPTED",False),(890,180,280,"READY_FOR_HANDOFF",False),(1310,180,242,"DELIVERED",True),(48,475,280,"REJECTED",True),(470,475,280,"CANCELLED",True)]
    for x,y,w,name,final in states:
        d.box(x,y,w,110,name,["Final state" if final else "Persisted order state"],"#e5f4ed" if final else "#ffead6", "#28734f" if final else "#b9712b", body=19)
    d.arrow([(328,215),(470,215)],"owner accepts",label_at=(399,154))
    d.arrow([(750,215),(890,215)],"owner marks ready",label_at=(820,154))
    d.arrow([(1170,215),(1310,215)],"requester confirms",label_at=(1240,154))
    d.arrow([(188,290),(188,475)],"owner rejects",label_at=(188,365))
    d.arrow([(328,260),(396,260),(396,525),(470,525)],"requester cancels",label_at=(388,421))
    d.arrow([(610,290),(610,475)],"owner cancels",label_at=(610,365))
    d.box(48,650,1504,140,"Transitions remain subject to persisted authorization and eligibility",["Trip state, participant identity and payment/refund rules are checked independently of this simplified graph.","Cancelling a paid accepted order requires a confirmed refund. Final orders retain their readable history.","Payment and refund statuses are separate state machines; the current payment backend simulates settlement."],"#edf1f8","#566985",body=20)
    d.text(48,813,"Source: OrderStatus, OrderRepository, OrderDetailsViewModel and firestore.rules on the revision above.",18,color=MUTED)
    d.save("commando-order-lifecycle")


def payments():
    d = Diagram(1160, "Command'o - Payment and refund status", "Simulated payment and refund state machines on main, with open pull requests and planned provider work.")
    d.text(48, 116, "Payment  (payments/{orderId})", 24, True)
    d.text(824, 116, "Refund  (refunds/{orderId})", 24, True)
    GREEN, RED, GREY, AMBER = ("#e5f4ed", "#28734f"), ("#fde9e7", "#b42318"), ("#eef0f5", "#737b8b"), ("#fff4e3", "#ba6a18")
    # Payment side.
    d.box(48, 190, 300, 100, "NO PAYMENT", ["Order ACCEPTED, unpaid"], *GREY, body=19)
    d.box(476, 190, 300, 100, "CONFIRMED", ["Read-only; unlocks handoff"], *GREEN, body=19)
    d.box(48, 420, 300, 100, "FAILED", ["Retry keeps the same ID"], *RED, body=19)
    d.box(476, 420, 300, 100, "PENDING", ["Provider callback only"], *AMBER, dashed=True, body=19)
    d.box(476, 600, 300, 100, "UNCERTAIN", ["Reconcile, never replay"], *AMBER, dashed=True, body=19)
    d.arrow([(348,240),(476,240)], "requester pays", label_at=(412,160))
    d.arrow([(198,290),(198,420)], "simulated failure", label_at=(198,342))
    d.arrow([(348,450),(412,450),(412,270),(476,270)], "retry", label_at=(412,330))
    d.arrow([(626,420),(626,290)], "trusted result", label_at=(626,342))
    d.arrow([(476,650),(198,650),(198,520)], "reconcile to an outcome", label_at=(337,622))
    d.box(48, 760, 728, 145, "Payment rules (main)", ["Only the requester pays, and only for an ACCEPTED order.", "Amount = persisted items + commission, immutable.", "The app writes only CONFIRMED or FAILED (simulation)."], "#edf1f8", "#566985", body=19)
    # Refund side.
    d.box(824, 190, 300, 100, "PAID CANCELLATION", ["Owner cancels a paid order"], *GREY, body=19)
    d.box(1252, 190, 300, 100, "CONFIRMED", ["Unlocks cancellation"], *GREEN, body=19)
    d.box(824, 420, 300, 100, "FAILED", ["Retry the same operation"], *RED, body=19)
    d.box(1252, 420, 300, 100, "PENDING", ["Status reconciliation only"], *AMBER, dashed=True, body=19)
    d.box(1252, 600, 300, 100, "UNCERTAIN", ["Reconcile, never replay"], *AMBER, dashed=True, body=19)
    d.arrow([(1124,240),(1252,240)], "refund-{orderId}", label_at=(1188,160))
    d.arrow([(974,290),(974,420)], "refund fails", label_at=(974,342))
    d.arrow([(1124,450),(1188,450),(1188,270),(1252,270)], "retry", label_at=(1188,330))
    d.arrow([(1402,420),(1402,290)], "backend result", label_at=(1402,342))
    d.arrow([(1252,650),(974,650),(974,520)], "reconcile to an outcome", label_at=(1113,622))
    d.box(824, 760, 728, 145, "Effect on the order (main + open PR)", ["Only a CONFIRMED refund authorizes CANCELLED.", "Lost cancellation reply: re-read the order (PR #514, open).", "Refund requests stay off until a trusted backend (#505)."], "#edf1f8", "#566985", body=19)
    d.box(48, 945, 1504, 150, "Delivery status on 1 December 2026", ["Merged: simulated payment and rules, checkout in Order Details (#522), refund gate on cancellation (#508).", "Open PR: #514 recovers lost cancellation replies. Open issue: #420 requires a confirmed payment before handoff.", "Planned: CHF provider #484, trusted refund backend #505, provider refund outcomes #506 / #507."], "#e7edf6", "#566985", body=19)
    d.text(48, 1115, "Green: final outcome. Red: failed, can be retried. Dashed: needs the provider or a trusted backend; not produced by the app today.", 18, color=MUTED)
    d.save("commando-payment-refund")


FULL_COMMIT = "02100946"
FULL_DATE = "3 December 2026"


def full_app():
    """Every feature area, from its ViewModels to its Firestore data and backend services."""
    d = Diagram(1830, "Command'o - Whole-app architecture by feature",
                "Feature areas from Compose screens and ViewModels to repositories, Firestore collections, Cloud Functions and Stripe.",
                width=2400, revision=FULL_COMMIT, reviewed=FULL_DATE)
    d.box(48, 125, 2304, 105, "Composition root", ["MainActivity  ->  CommandoApp (NavHost, CommandoScreens)  ->  rememberSessionDependencies: account-keyed graph, session-bound repositories, Android services"], "#e7edf6", "#566985", body=19)
    lanes = [
        ("Account & profile",
         ["Auth, PasswordReset", "VerifyEmail, Session", "Profile, PublicName(Writes)", "UsualDeliveryLocation", "PayoutOnboarding"],
         ["AuthRepositoryFirebase", "ProfilePhoto, PublicProfile", "UsualDeliveryLocation", "PayoutOnboarding (callable)"],
         ["Firebase Auth (EPFL only)", "publicProfiles, profilePhotos", "stripeBeneficiaries", "fn startStripeOnboarding", "fn getStripeOnboardingStatus"]),
        ("Trips, discovery & map",
         ["Home, AvailableTrips", "TripLocationFilter", "SavedTripSearch", "CreateTrip, MyTrips", "TripDetails, TripEarnings", "TripMap, LiveMap, MapLocation", "PositionSharing, OrderTracking"],
         ["TripRepositoryFirestore", "SavedTripSearch (local)", "CommandoPositionRepository", "DeviceLocationProvider"],
         ["trips, discovery, viewers", "tripOrderCounterWrites", "commandoPositions", "SharedPreferences presets"]),
        ("Catalogue & orders",
         ["Catalogue, ReviewOrder", "MyOrders, IncomingOrders", "OrderDetails, SessionOrder", "ShoppingChecklist"],
         ["ProductRepositoryFirestore", "OrderRepositoryFirestore", "ShoppingChecklistRepository", "SubstitutionRepository"],
         ["stores/{id}/products", "users/{id}/favourites", "orders", "orders/* substitutions", "shoppingChecklists"]),
        ("Negotiation & payments",
         ["OrderNegotiation", "Checkout", "Order Details payment", "and refund state"],
         ["OrderNegotiationRepository", "  (adapter pending: #551)", "PaymentRepositoryFirestore", "TransactionalPaymentRepo"],
         ["payments, refunds", "stripePayments", "fn startStripePayment", "fn getStripePaymentStatus", "fn stripePaymentWebhook"]),
        ("Chat, delays & meetups",
         ["OrderChat", "MeetupActions", "Delay messages"],
         ["OrderChatRepositoryFirestore"],
         ["orders/{id}/messages", "Meetup proposals", "(location, time, answer)"]),
        ("Notifications & ratings",
         ["Notifications (inbox)", "TripRating", "Order Details rating"],
         ["NotificationRepository", "RatingRepositoryFirestore"],
         ["orderEvents", "users/*/notifications", "users/*/preferences", "ratings, ratingSummaries", "reliabilitySummaries"]),
    ]
    w, gap = 364, 24
    for i, (name, ui, repo, data) in enumerate(lanes):
        x = 48 + i * (w + gap)
        cx = x + w // 2
        d.box(x, 290, w, 280, name, ui, "#e4f0ff", body=18)
        d.box(x, 630, w, 190, "Repositories", repo, "#ffead6", "#b9712b", body=18)
        d.box(x, 880, w, 250, "Firestore and backend", data, "#e5f4ed", "#28734f", body=18)
        d.arrow([(cx, 230), (cx, 290)])
        d.arrow([(cx, 570), (cx, 630)], "calls" if i == 0 else None, label_at=(cx, 588))
        d.arrow([(cx, 820), (cx, 880)], "SDK / callable" if i == 0 else None, label_at=(cx, 838))
    platform = [
        ("Firebase Authentication", ["Email/password and Google", "Verified @epfl.ch only"]),
        ("Cloud Firestore + rules", ["firestore.rules authorizes", "every read and write"]),
        ("Cloud Functions (europe-west6)", ["6 Stripe functions", "Webhook writes CONFIRMED"]),
        ("Stripe sandbox", ["Connect onboarding, CHF", "Card / TWINT intents"]),
        ("Android platform", ["Connectivity, coarse location", "SharedPreferences, locale"]),
    ]
    pw = (2304 - 4 * gap) // 5
    for i, (name, lines) in enumerate(platform):
        d.box(48 + i * (pw + gap), 1190, pw, 125, name, lines, "#eef0f5", "#737b8b", body=18)
    d.arrow([(1200, 1130), (1200, 1190)], "all feature data goes through these services", label_at=(1200, 1148))
    d.box(48, 1375, 1140, 185, "Session, cache and offline (cross-cutting)", ["SessionGuard: no late result crosses accounts", "SessionCache: server-confirmed values in memory", "FirestoreWriteGate + cache purge on sign-out", "ConnectivityMonitor: a network hint, not a proof"], "#edf1f8", "#566985", body=18)
    d.box(1212, 1375, 1140, 185, "Shared domain models (model/)", ["Trip, Order, Product, OrderTerms, OrderNegotiation", "Payment, Refund, Rating, Substitution, OrderNotification", "Typed results: Order/Trip/Product/Rating/PaymentResult", "(one generic Result type is still to do: M2 feedback)"], "#eef0f5", "#737b8b", body=18)
    d.box(48, 1610, 2304, 160, "Planned in Sprint 9 - not on main yet", ["Negotiation adapter #551  |  Stripe checkout on Android #486  |  Refund backend and outcomes #505-#507  |  Substitution UI #490", "Multi-store trips #569  |  Receipts and final amount #572  |  Commando payouts #571  |  Arrival and order problems #573", "Offline shopping and private handoff details #574  |  Unpaid-order expiry and received reviews #570  |  Shared contracts #568"], "#fff4e3", "#ba6a18", dashed=True, body=19)
    d.text(48, 1792, "Blue: screens and their ViewModels (read-only StateFlow). Orange: repository contracts and adapters. Green: persisted data and backend. Dashed: planned work, not wired into main.", 18, color=MUTED)
    d.save("commando-architecture-full")


if __name__ == "__main__":
    overview()
    lifecycle()
    payments()
    full_app()
