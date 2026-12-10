"""Render the wiki diagrams as editable SVG and PNG (requires Pillow).

Run from the wiki checkout: python3 diagrams/render_architecture.py
AI assistance: OpenAI Codex. Content audited against main at the revision below.
"""
from html import escape
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "c0b21731"
REVIEW_DATE = "10 December 2026"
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
    """One diagram: each component once, each connection labelled with what it uses."""
    d = Diagram(1300, "Command'o - Architecture and connections",
                "Android app components, Firebase and Stripe services, and what each connection uses.")
    d.box(48, 130, 1504, 740, "Android app  (Kotlin, Jetpack Compose, MVVM)", [], "#f3f6fb", "#566985")
    d.box(88, 190, 612, 100, "Composition root", ["CommandoApp (NavHost) + per-account dependencies"], "#e7edf6", "#566985", body=19)
    d.box(88, 360, 612, 95, "Compose screens", ["Feature screens, shared components, Coil images"], "#e4f0ff", body=19)
    d.box(88, 525, 612, 95, "ViewModels", ["One per feature, read-only StateFlow state"], "#fff4ce", "#ad7c13", body=19)
    d.box(88, 690, 612, 130, "Repositories", ["Interfaces + Firestore and callable adapters", "Fakes replace them in tests"], "#ffead6", "#b9712b", body=19)
    d.box(790, 190, 360, 100, "Stripe PaymentSheet", ["Card / TWINT entry, Android SDK"], "#f1ecfb", "#6a4fb3", body=18)
    d.box(790, 345, 540, 145, "Android services", ["Connectivity (network hint)", "GPS: coarse fix, repeated while sharing a trip", "Camera + picker (profile, reference, receipts)"], "#edf1f8", "#566985", body=18)
    d.box(790, 525, 540, 125, "SessionCache", ["Server-confirmed values, one account", "Write gate, cache purge on sign-out"], "#edf1f8", "#566985", body=18)
    d.box(790, 690, 540, 145, "Local storage", ["SharedPreferences (presets, usual spot)", "Firestore offline cache", "Bundled campus map (OSM)"], "#edf1f8", "#566985", body=18)
    d.box(48, 960, 320, 140, "Firebase Auth", ["Email/password, Google", "Verified @epfl.ch token"], "#e5f4ed", "#28734f", body=18)
    d.box(398, 960, 350, 140, "Cloud Firestore", ["Orders, trips, chat, payments,", "receipts, problems, positions", "firestore.rules on each request"], "#e5f4ed", "#28734f", body=18)
    d.box(778, 960, 350, 140, "Cloud Functions", ["20 functions, europe-west6", "Terms, checklist, problems,", "payments, refunds, payouts"], "#e5f4ed", "#28734f", body=18)
    d.box(1232, 960, 320, 140, "Stripe (sandbox)", ["Connect accounts, CHF", "Payments, refunds, transfers"], "#f1ecfb", "#6a4fb3", body=18)
    # Inside the app.
    d.arrow([(394, 290), (394, 360)], "routes + injected factories", label_at=(394, 314))
    d.arrow([(230, 455), (230, 525)], "user actions", label_at=(230, 479))
    d.arrow([(560, 525), (560, 455)], "StateFlow<UiState>", color=BLUE, label_at=(560, 479))
    d.arrow([(394, 620), (394, 690)], "suspend calls, Flow", label_at=(394, 644))
    d.arrow([(790, 420), (745, 420), (745, 560), (700, 560)])
    d.arrow([(700, 590), (790, 590)], color=BLUE)
    d.arrow([(790, 610), (700, 610)], color=BLUE)
    d.arrow([(700, 755), (790, 755)])
    d.arrow([(650, 360), (650, 325), (970, 325), (970, 290)], "client secret", label_at=(810, 314))
    # App to cloud.
    d.arrow([(208, 820), (208, 960)], "Auth SDK", label_at=(208, 900))
    d.arrow([(560, 820), (560, 960)], "Firestore SDK", label_at=(560, 900))
    d.arrow([(680, 820), (680, 860), (953, 860), (953, 960)], "HTTPS callable + ID token", label_at=(953, 900))
    d.arrow([(1150, 240), (1392, 240), (1392, 960)], "confirm with Stripe SDK", label_at=(1392, 600))
    # Backend.
    d.arrow([(1128, 1000), (1232, 1000)], "API", label_at=(1180, 970))
    d.arrow([(1232, 1050), (1128, 1050)], "webhook", label_at=(1180, 1058))
    d.arrow([(953, 1100), (953, 1150), (573, 1150), (573, 1100)], "Admin SDK: trusted writes (terms, checklist, problems, payments, payouts)", label_at=(763, 1139))
    d.text(48, 1215, "Grey arrows: calls and data. Blue: observed state and cache exchange. Each component appears once; the table below lists what each connection carries.", 18, color=MUTED)
    d.text(48, 1243, "Firestore rules and the callables both check the caller's Firebase ID token (verified @epfl.ch account).", 18, color=MUTED)
    d.save("commando-architecture-overview")


def lifecycle():
    d = Diagram(850, "Command'o - Order status lifecycle", "Authorized order transitions, including trip-owner cancellation and unpaid expiry of accepted orders.")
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
