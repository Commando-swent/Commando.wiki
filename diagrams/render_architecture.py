"""Render the wiki diagrams as editable SVG and PNG (requires Pillow).

Run from the wiki checkout: python3 diagrams/render_architecture.py
AI assistance: OpenAI Codex. Content audited against main at the revision below.
"""
from html import escape
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "cf90fe6d"
REVIEW_DATE = "18 December 2026"
INK = "#17243a"
MUTED = "#53647a"
BLUE = "#2563a6"


def font(size, bold=False):
    names = (["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold else
             ["/System/Library/Fonts/Supplemental/Arial.ttf", "C:/Windows/Fonts/arial.ttf",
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
    """One MVVM diagram: each layer and service once, each connection labelled with what it uses."""
    d = Diagram(1250, "Command'o - MVVM architecture and connections",
                "View, ViewModel and Model layers of the Android app, the Android and Stripe SDKs, and the Firebase and Stripe services.")
    view, vm, model = ("#e4f0ff", BLUE), ("#fff4ce", "#ad7c13"), ("#ffead6", "#b9712b")
    green, purple, grey = ("#e5f4ed", "#28734f"), ("#f1ecfb", "#6a4fb3"), ("#edf1f8", "#566985")
    d.box(48, 125, 1036, 790, "Android app", [], "#f3f6fb", "#566985")
    # One band per MVVM layer; the sub-boxes group features, not classes.
    d.box(72, 180, 988, 190, "VIEW  -  Jetpack Compose", [], *view)
    d.box(96, 232, 270, 120, "Navigation", ["CommandoApp NavHost", "per-account wiring"], "#ffffff", BLUE, body=18)
    d.box(386, 232, 420, 120, "Feature screens", ["Account, profile, trips, catalogue, maps", "orders, shopping, chat, notifications"], "#ffffff", BLUE, body=18)
    d.box(826, 232, 210, 120, "Shared UI", ["Components, theme", "Coil images"], "#ffffff", BLUE, body=18)
    d.box(72, 440, 988, 190, "VIEWMODEL  -  androidx.lifecycle", [], *vm)
    d.box(96, 492, 640, 120, "Feature ViewModels", ["One per flow, read-only StateFlow<UiState>", "Validate input, call repositories"], "#ffffff", vm[1], body=18)
    d.box(756, 492, 280, 120, "Shared session state", ["Signed-in session", "Order carts"], "#ffffff", vm[1], body=18)
    d.box(72, 700, 988, 190, "MODEL  -  repositories and data", [], *model)
    d.box(96, 752, 440, 120, "Repositories", ["Interface per feature + implementation", "Fakes replace them in tests"], "#ffffff", model[1], body=18)
    d.box(556, 752, 220, 120, "Data models", ["Kotlin data classes", "used by all layers"], "#ffffff", model[1], body=18)
    d.box(796, 752, 240, 120, "Local sources", ["Session cache, prefs", "Location, network"], "#ffffff", model[1], body=18)
    # Platform SDKs beside the app code.
    d.box(1200, 200, 352, 120, "Stripe PaymentSheet", ["Card or TWINT entry", "Stripe Android SDK"], *purple, body=18)
    d.box(1200, 440, 300, 178, "Android services", ["Camera, photo picker", "Coarse location, network", "Credential Manager", "Browser for Stripe Connect"], *grey, body=18)
    # Backend services.
    d.box(48, 1000, 290, 140, "Firebase Auth", ["Email/password, Google", "Verified email"], *green, body=18)
    d.box(368, 1000, 290, 140, "Cloud Firestore", ["App data, live updates", "Security rules"], *green, body=18)
    d.box(778, 1000, 320, 140, "Cloud Functions", ["Trusted order steps", "Payments, refunds, payouts"], *green, body=18)
    d.box(1232, 1000, 320, 140, "Stripe (sandbox)", ["Payments, refunds", "Connect payouts, CHF"], *purple, body=18)
    # Between layers: grey arrows are calls, blue arrows are data coming back.
    d.arrow([(231, 370), (231, 440)], "creates via factories", label_at=(231, 393))
    d.arrow([(480, 370), (480, 440)], "user actions", label_at=(480, 393))
    d.arrow([(700, 440), (700, 370)], "StateFlow<UiState>", color=BLUE, label_at=(700, 393))
    d.arrow([(300, 630), (300, 700)], "suspend functions", label_at=(300, 653))
    d.arrow([(560, 700), (560, 630)], "Flow", color=BLUE, label_at=(560, 653))
    d.arrow([(1060, 239), (1200, 239)], "client secret", label_at=(1130, 210))
    d.arrow([(1200, 280), (1060, 280)], "result", color=BLUE, label_at=(1130, 290))
    d.arrow([(1060, 340), (1290, 340), (1290, 440)], "Android UI APIs", label_at=(1290, 382))
    d.arrow([(1060, 812), (1350, 812), (1350, 618)], "Android APIs", label_at=(1350, 690))
    # App to backend.
    d.arrow([(193, 890), (193, 1000)], "Auth SDK", label_at=(193, 955))
    d.arrow([(390, 890), (390, 1000)], "Firestore SDK", label_at=(390, 955))
    d.arrow([(550, 1000), (550, 890)], "live snapshots", color=BLUE, label_at=(550, 955))
    d.arrow([(670, 890), (670, 945), (938, 945), (938, 1000)], "HTTPS callable + ID token", label_at=(938, 960))
    d.arrow([(1530, 320), (1530, 1000)], "Stripe SDK", label_at=(1530, 900))
    d.arrow([(778, 1045), (658, 1045)], "Admin SDK", label_at=(718, 1016))
    d.arrow([(658, 1100), (778, 1100)], "triggers", color=BLUE, label_at=(718, 1108))
    d.arrow([(1098, 1045), (1232, 1045)], "Stripe API", label_at=(1165, 1016))
    d.arrow([(1232, 1100), (1098, 1100)], "webhook", color=BLUE, label_at=(1165, 1108))
    d.text(48, 1170, "Grey arrows show calls. Blue arrows show results, live updates and events.", 18, color=MUTED)
    d.text(48, 1198, "The map uses bundled OpenStreetMap data. The app computes walking routes on the device, even offline.", 18, color=MUTED)
    d.save("commando-architecture-overview")


def lifecycle():
    d = Diagram(850, "Command'o - Order status lifecycle", "Authorized order transitions, including trip-owner cancellation and unpaid expiry of accepted orders.", revision="c0b21731", reviewed="10 December 2026")
    states = [(48,180,280,"PENDING",False),(470,180,280,"ACCEPTED",False),(890,180,280,"READY_FOR_HANDOFF",False),(1310,180,242,"DELIVERED",True),(48,475,280,"REJECTED",True),(470,475,280,"CANCELLED",True)]
    for x,y,w,name,final in states:
        d.box(x,y,w,110,name,["Final state" if final else "Persisted order state"],"#e5f4ed" if final else "#ffead6", "#28734f" if final else "#b9712b", body=19)
    d.arrow([(328,215),(470,215)],"owner accepts",label_at=(399,154))
    d.arrow([(750,215),(890,215)],"owner marks ready",label_at=(820,154))
    d.arrow([(1170,215),(1310,215)],"requester confirms",label_at=(1240,154))
    d.arrow([(188,290),(188,475)],"owner rejects",label_at=(188,365))
    d.arrow([(328,260),(396,260),(396,525),(470,525)],"requester cancels",label_at=(388,421))
    d.arrow([(610,290),(610,475)],"owner cancels or payment overdue",label_at=(610,365))
    d.box(48,650,1504,140,"Transitions remain subject to persisted authorization and eligibility",["Trip state, participant identity and payment/refund rules are checked independently of this simplified graph.","Cancelling a paid accepted order requires a confirmed refund. Final orders retain their readable history.","Payment and refund statuses are separate: Stripe confirms them through the trusted Cloud Functions."],"#edf1f8","#566985",body=20)
    d.text(48,813,"Source: OrderStatus, OrderRepository, OrderDetailsViewModel and firestore.rules on the revision above.",18,color=MUTED)
    d.save("commando-order-lifecycle")


if __name__ == "__main__":
    overview()
    lifecycle()
