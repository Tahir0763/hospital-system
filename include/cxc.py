from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm, inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.platypus.flowables import Flowable
from reportlab.graphics.shapes import (
    Drawing, Rect, String, Line, Polygon, Group,
    Circle, Ellipse
)
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Path, PolyLine
from reportlab.lib.colors import HexColor
import reportlab.lib.colors as rl_colors

# ─── Color Palette ──────────────────────────────────────────────────────────
C_DEEP   = HexColor("#0D2137")  # dark navy
C_BLUE   = HexColor("#1A6BAE")  # medium blue
C_LIGHT  = HexColor("#3FA8D5")  # light blue
C_ACCENT = HexColor("#E74C3C")  # red accent
C_GREEN  = HexColor("#27AE60")
C_ORANGE = HexColor("#F39C12")
C_PURPLE = HexColor("#8E44AD")
C_GRAY1  = HexColor("#F4F6F9")  # very light gray bg
C_GRAY2  = HexColor("#BDC3C7")  # medium gray
C_GRAY3  = HexColor("#7F8C8D")  # dark gray text
C_WHITE  = colors.white
C_BLACK  = colors.black
C_ICU    = HexColor("#C0392B")
C_ISO    = HexColor("#8E44AD")
C_GEN    = HexColor("#1A6BAE")

PAGE_W, PAGE_H = A4

# ─── Styles ─────────────────────────────────────────────────────────────────
styles = getSampleStyleSheet()

def make_style(name, parent='Normal', **kwargs):
    return ParagraphStyle(name, parent=styles[parent], **kwargs)

S_TITLE      = make_style('S_TITLE',      'Title',   fontSize=28, textColor=C_DEEP,
                          fontName='Helvetica-Bold', spaceAfter=6, alignment=TA_CENTER)
S_SUBTITLE   = make_style('S_SUBTITLE',   fontSize=14, textColor=C_BLUE,
                          fontName='Helvetica-Bold', alignment=TA_CENTER, spaceAfter=4)
S_AUTHOR     = make_style('S_AUTHOR',     fontSize=11, textColor=C_GRAY3,
                          fontName='Helvetica', alignment=TA_CENTER, spaceAfter=3)
S_DATE       = make_style('S_DATE',       fontSize=10, textColor=C_GRAY3,
                          fontName='Helvetica-Oblique', alignment=TA_CENTER)
S_H1         = make_style('S_H1',         'Heading1', fontSize=16, textColor=C_WHITE,
                          fontName='Helvetica-Bold', spaceAfter=8, spaceBefore=14)
S_H2         = make_style('S_H2',         'Heading2', fontSize=12, textColor=C_DEEP,
                          fontName='Helvetica-Bold', spaceAfter=6, spaceBefore=10,
                          borderPad=4)
S_H3         = make_style('S_H3',         'Heading3', fontSize=11, textColor=C_BLUE,
                          fontName='Helvetica-Bold', spaceAfter=4, spaceBefore=8)
S_BODY       = make_style('S_BODY',       fontSize=10, textColor=C_DEEP,
                          fontName='Helvetica', spaceAfter=5, leading=15,
                          alignment=TA_JUSTIFY)
S_CELL       = make_style('S_CELL',       fontSize=8.5, textColor=C_DEEP,
                          fontName='Helvetica', leading=11)
S_CODE       = make_style('S_CODE',       fontSize=8.5, textColor=HexColor("#2C3E50"),
                          fontName='Courier', backColor=HexColor("#F0F3F4"),
                          spaceAfter=4, leading=13, leftIndent=10, rightIndent=10,
                          borderPad=6)
S_BULLET     = make_style('S_BULLET',     fontSize=10, textColor=C_DEEP,
                          fontName='Helvetica', leftIndent=16, spaceAfter=3,
                          leading=14)
S_TOC_ENTRY  = make_style('S_TOC_ENTRY',  fontSize=11, fontName='Helvetica',
                          textColor=C_DEEP, spaceAfter=4)
S_TOC_SUB    = make_style('S_TOC_SUB',    fontSize=10, fontName='Helvetica',
                          textColor=C_GRAY3, leftIndent=20, spaceAfter=2)
S_CAPTION    = make_style('S_CAPTION',    fontSize=9, fontName='Helvetica-Oblique',
                          textColor=C_GRAY3, alignment=TA_CENTER, spaceAfter=8)
S_LABEL      = make_style('S_LABEL',      fontSize=9, fontName='Helvetica-Bold',
                          textColor=C_BLUE)

# ─── Header / Footer ────────────────────────────────────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    w, h = A4
    # Header bar
    canvas.setFillColor(C_DEEP)
    canvas.rect(0, h - 22*mm, w, 22*mm, fill=1, stroke=0)
    canvas.setFillColor(C_WHITE)
    canvas.setFont('Helvetica-Bold', 9)
    canvas.drawString(15*mm, h - 13*mm, "Hospital Patient Triage & Bed Allocator")
    canvas.setFont('Helvetica', 8)
    canvas.drawRightString(w - 15*mm, h - 13*mm, "CL2006 Operating Systems Lab  |  FAST-NUCES")
    # Footer bar
    canvas.setFillColor(C_DEEP)
    canvas.rect(0, 0, w, 14*mm, fill=1, stroke=0)
    canvas.setFillColor(C_WHITE)
    canvas.setFont('Helvetica', 8)
    canvas.drawString(15*mm, 5*mm, "Spring 2026  |  FAST-NUCES, CFD Campus")
    canvas.drawRightString(w - 15*mm, 5*mm, f"Page {doc.page}")
    canvas.restoreState()

def on_first_page(canvas, doc):
    canvas.saveState()
    canvas.restoreState()

# ─── Section Header Flowable ─────────────────────────────────────────────────
class SectionHeader(Flowable):
    def __init__(self, num, title, width=None):
        super().__init__()
        self.num   = num
        self.title = title
        self.width = width or (PAGE_W - 40*mm)
        self.height = 22

    def draw(self):
        c = self.canv
        w = self.width
        # Background bar
        c.setFillColor(C_DEEP)
        c.roundRect(0, 0, w, self.height, 3, fill=1, stroke=0)
        # Number badge
        c.setFillColor(C_LIGHT)
        c.roundRect(4, 3, 24, 16, 3, fill=1, stroke=0)
        c.setFillColor(C_WHITE)
        c.setFont('Helvetica-Bold', 9)
        c.drawCentredString(16, 9, str(self.num))
        # Title
        c.setFillColor(C_WHITE)
        c.setFont('Helvetica-Bold', 13)
        c.drawString(36, 6, self.title)

    def wrap(self, avail_w, avail_h):
        return self.width, self.height + 6

# ─── Sub-Section Header ──────────────────────────────────────────────────────
class SubHeader(Flowable):
    def __init__(self, title, color=C_BLUE, width=None):
        super().__init__()
        self.title = title
        self.color = color
        self.width = width or (PAGE_W - 40*mm)

    def draw(self):
        c = self.canv
        c.setFillColor(self.color)
        c.rect(0, 0, 4, 16, fill=1, stroke=0)
        c.setFillColor(self.color)
        c.setFont('Helvetica-Bold', 11)
        c.drawString(10, 4, self.title)

    def wrap(self, avail_w, avail_h):
        return self.width, 22

# ─── Architecture Diagram ────────────────────────────────────────────────────
class ArchDiagram(Flowable):
    def __init__(self, width=480, height=310):
        super().__init__()
        self.width  = width
        self.height = height

    def _box(self, c, x, y, w, h, label, sublabel=None, fill=C_BLUE, text_color=C_WHITE, radius=6):
        c.setFillColor(fill)
        c.setStrokeColor(C_DEEP)
        c.setLineWidth(1)
        c.roundRect(x, y, w, h, radius, fill=1, stroke=1)
        c.setFillColor(text_color)
        c.setFont('Helvetica-Bold', 8.5)
        ty = y + h/2 + (4 if sublabel else 0)
        c.drawCentredString(x + w/2, ty, label)
        if sublabel:
            c.setFont('Helvetica-Oblique', 7)
            c.setFillColor(HexColor("#D6EAF8") if text_color == C_WHITE else C_GRAY3)
            c.drawCentredString(x + w/2, y + h/2 - 7, sublabel)

    def _arrow(self, c, x1, y1, x2, y2, label="", color=C_GRAY2):
        c.setStrokeColor(color)
        c.setLineWidth(1.2)
        c.line(x1, y1, x2, y2)
        # arrowhead
        import math
        ang = math.atan2(y2 - y1, x2 - x1)
        size = 7
        c.setFillColor(color)
        p = c.beginPath()
        p.moveTo(x2, y2)
        p.lineTo(x2 - size * math.cos(ang - 0.4), y2 - size * math.sin(ang - 0.4))
        p.lineTo(x2 - size * math.cos(ang + 0.4), y2 - size * math.sin(ang + 0.4))
        p.close()
        c.drawPath(p, fill=1, stroke=0)
        if label:
            mx, my = (x1+x2)/2, (y1+y2)/2
            c.setFillColor(C_GRAY3)
            c.setFont('Helvetica-Oblique', 6.5)
            c.drawCentredString(mx, my + 4, label)

    def draw(self):
        c = self.canv
        W, H = self.width, self.height

        # Background
        c.setFillColor(C_GRAY1)
        c.roundRect(0, 0, W, H, 8, fill=1, stroke=0)

        # Title
        c.setFillColor(C_DEEP)
        c.setFont('Helvetica-Bold', 9)
        c.drawCentredString(W/2, H - 14, "System Architecture — Hospital Patient Triage & Bed Allocator")

        # ── Row layout (bottom to top) ──
        # Row 1 (bottom): Shared Memory
        # Row 2: Nurse Threads
        # Row 3: Scheduler + Patient Sim
        # Row 4 (top): Bash Scripts + Receptionist

        bw, bh = 110, 34

        # Bash scripts (top-left)
        self._box(c, 20,  H-75, bw, bh, "triage.sh /", "stress_test.sh", fill=HexColor("#117A65"), radius=5)
        # Receptionist (top-right of bash)
        self._box(c, 180, H-75, bw, bh, "Receptionist", "Thread (Producer)", fill=C_BLUE)
        # Priority Queue (middle)
        self._box(c, 180, H-145, bw, bh, "Priority", "Min-Heap Queue", fill=HexColor("#2E86C1"))
        # Scheduler
        self._box(c, 340, H-145, bw, bh, "Scheduler", "Thread (Consumer)", fill=C_DEEP)
        # Patient Simulator
        self._box(c, 340, H-215, bw, bh, "patient_simulator", "fork()+execv()", fill=HexColor("#6C3483"))
        # Nurse Threads
        self._box(c, 20,  H-215, 130, bh, "Nurse Threads", "ICU | Isolation | General", fill=HexColor("#117A65"))
        # Shared Memory
        self._box(c, 180, H-285, bw, bh, "POSIX Shared Mem", "/hospital_beds", fill=HexColor("#784212"))
        # SIM_FIFO
        self._box(c, 340, H-285, bw, bh, "SIM_FIFO", "Discharge Signal", fill=HexColor("#5D6D7E"))
        # TRIAGE_FIFO
        self._box(c, 20,  H-145, 110, bh, "TRIAGE_FIFO", "Named Pipe", fill=HexColor("#5D6D7E"))

        # Arrows
        mid = bw / 2
        # Bash → TRIAGE_FIFO
        self._arrow(c, 20+bw/2, H-75, 20+110/2, H-111, "write", color=HexColor("#117A65"))
        # TRIAGE_FIFO → Receptionist
        self._arrow(c, 20+110, H-128, 180, H-58, "read", color=C_LIGHT)
        # Receptionist → Priority Queue
        self._arrow(c, 180+mid, H-75, 180+mid, H-111, "push()", color=C_BLUE)
        # Priority Queue → Scheduler
        self._arrow(c, 180+bw, H-128, 340, H-128, "pop()", color=C_BLUE)
        # Scheduler → Patient Sim
        self._arrow(c, 340+mid, H-145, 340+mid, H-181, "fork/execv", color=C_PURPLE)
        # Patient Sim → SIM_FIFO
        self._arrow(c, 340+mid, H-215, 340+mid, H-251, "DISCHARGE", color=C_PURPLE)
        # SIM_FIFO → Nurse Threads
        self._arrow(c, 340, H-268, 150, H-198, "read", color=HexColor("#5D6D7E"))
        # Nurse → Shared Mem
        self._arrow(c, 85, H-215, 180+mid, H-268, "free()", color=HexColor("#117A65"))
        # Scheduler ↔ Shared Mem
        self._arrow(c, 340+mid, H-145+4, 180+mid+bw, H-268+bh/2, "alloc()", color=C_ORANGE)

    def wrap(self, avail_w, avail_h):
        return self.width, self.height

# ─── Memory Layout Diagram ───────────────────────────────────────────────────
class MemoryDiagram(Flowable):
    def __init__(self, width=460, height=200):
        super().__init__()
        self.width  = width
        self.height = height

    def draw(self):
        c = self.canv
        W, H = self.width, self.height
        c.setFillColor(C_GRAY1)
        c.roundRect(0, 0, W, H, 6, fill=1, stroke=0)
        c.setFillColor(C_DEEP)
        c.setFont('Helvetica-Bold', 9)
        c.drawCentredString(W/2, H - 12, "Hospital Bed Memory Layout — Contiguous Care Unit Partitions")

        # Draw a single horizontal strip of beds
        start_x = 20
        top_y   = H - 30
        unit_w  = (W - 40) / 32  # 32 total units
        unit_h  = 44

        # ICU: 4 partitions × 3 units = 12 units
        icu_units = 12
        iso_units = 8
        gen_units = 12

        def draw_ward(label, start_u, n_units, color, partitions, units_per):
            x = start_x + start_u * unit_w
            w = n_units * unit_w
            # big outer rect
            c.setFillColor(color)
            c.setStrokeColor(C_WHITE)
            c.setLineWidth(1.5)
            c.rect(x, top_y - unit_h, w, unit_h, fill=1, stroke=1)
            # partition dividers
            for i in range(1, partitions):
                px = x + i * units_per * unit_w
                c.setStrokeColor(C_WHITE)
                c.setLineWidth(2)
                c.line(px, top_y - unit_h, px, top_y)
            # label
            c.setFillColor(C_WHITE)
            c.setFont('Helvetica-Bold', 9)
            c.drawCentredString(x + w/2, top_y - unit_h/2 + 8, label)
            c.setFont('Helvetica', 7)
            c.drawCentredString(x + w/2, top_y - unit_h/2 - 5, f"{partitions} partitions × {units_per} units")

        draw_ward("ICU Ward",       0,               icu_units, C_ICU, 4, 3)
        draw_ward("Isolation Ward", icu_units,       iso_units, C_ISO, 4, 2)
        draw_ward("General Ward",   icu_units+iso_units, gen_units, C_GEN, 12, 1)

        # Unit index numbers below
        c.setFillColor(C_GRAY3)
        c.setFont('Helvetica', 6)
        for i in range(32):
            x = start_x + i * unit_w + unit_w/2
            c.drawCentredString(x, top_y - unit_h - 10, str(i))

        c.setFont('Helvetica-Oblique', 7.5)
        c.setFillColor(C_GRAY3)
        c.drawCentredString(W/2, top_y - unit_h - 22, "Unit Index (0–31)  |  Total = 32 Care Units")

        # Legend
        lx = 30
        ly = 20
        for lbl, col in [("ICU (12 units)", C_ICU), ("Isolation (8 units)", C_ISO), ("General (12 units)", C_GEN)]:
            c.setFillColor(col)
            c.rect(lx, ly, 12, 9, fill=1, stroke=0)
            c.setFillColor(C_DEEP)
            c.setFont('Helvetica', 7.5)
            c.drawString(lx + 15, ly + 1, lbl)
            lx += 120

    def wrap(self, avail_w, avail_h):
        return self.width, self.height

# ─── Gantt Chart ─────────────────────────────────────────────────────────────
class GanttChart(Flowable):
    def __init__(self, width=460, height=160):
        super().__init__()
        self.width  = width
        self.height = height

    def draw(self):
        c = self.canv
        W, H = self.width, self.height
        c.setFillColor(C_GRAY1)
        c.roundRect(0, 0, W, H, 6, fill=1, stroke=0)
        c.setFillColor(C_DEEP)
        c.setFont('Helvetica-Bold', 9)
        c.drawCentredString(W/2, H - 12, "CPU Scheduling — Priority Scheduling Gantt Chart")

        patients = [
            {"name": "Alice_1 (P1)",  "start": 0, "end": 14, "color": C_ICU},
            {"name": "Bob_2 (P1)",    "start": 0, "end": 8,  "color": C_ISO},
            {"name": "Carlos_3 (P3)", "start": 1, "end": 6,  "color": C_GEN},
        ]

        max_time = 14
        bar_h    = 22
        bar_gap  = 10
        left_x   = 110
        chart_w  = W - left_x - 20
        top_y    = H - 30

        # Time axis
        c.setStrokeColor(C_GRAY2)
        c.setLineWidth(0.5)
        for t in range(0, max_time + 1, 2):
            tx = left_x + (t / max_time) * chart_w
            c.line(tx, top_y - (len(patients)) * (bar_h + bar_gap) - 5, tx, top_y + 4)
            c.setFillColor(C_GRAY3)
            c.setFont('Helvetica', 7)
            c.drawCentredString(tx, top_y - len(patients) * (bar_h + bar_gap) - 16, f"t={t}s")

        for i, p in enumerate(patients):
            y = top_y - (i + 1) * (bar_h + bar_gap)
            x1 = left_x + (p["start"] / max_time) * chart_w
            x2 = left_x + (p["end"] / max_time) * chart_w
            # Label
            c.setFillColor(C_DEEP)
            c.setFont('Helvetica', 8)
            c.drawRightString(left_x - 6, y + bar_h/2 - 4, p["name"])
            # Bar
            c.setFillColor(p["color"])
            c.setStrokeColor(C_WHITE)
            c.setLineWidth(1)
            c.roundRect(x1, y, x2 - x1, bar_h, 3, fill=1, stroke=1)
            # Duration label
            c.setFillColor(C_WHITE)
            c.setFont('Helvetica-Bold', 7.5)
            dur = p["end"] - p["start"]
            c.drawCentredString((x1 + x2) / 2, y + bar_h/2 - 4, f"{dur}s")

        # Metrics box
        mx = left_x
        my = 8
        c.setFillColor(HexColor("#EBF5FB"))
        c.roundRect(mx, my, chart_w, 22, 3, fill=1, stroke=0)
        c.setFillColor(C_DEEP)
        c.setFont('Helvetica-Bold', 8)
        c.drawString(mx + 8, my + 7, "Avg Waiting Time: 0.00 s")
        c.drawCentredString(mx + chart_w/2, my + 7, "|")
        c.drawRightString(mx + chart_w - 8, my + 7, "Avg Turnaround Time: 9.00 s")

    def wrap(self, avail_w, avail_h):
        return self.width, self.height

# ─── Semaphore State Diagram ─────────────────────────────────────────────────
class SemaphoreDiagram(Flowable):
    def __init__(self, width=460, height=160):
        super().__init__()
        self.width  = width
        self.height = height

    def draw(self):
        c = self.canv
        W, H = self.width, self.height
        c.setFillColor(C_GRAY1)
        c.roundRect(0, 0, W, H, 6, fill=1, stroke=0)
        c.setFillColor(C_DEEP)
        c.setFont('Helvetica-Bold', 9)
        c.drawCentredString(W/2, H - 12, "ICU Semaphore State — Blocked & Released Scenario")

        states = [
            {"label": "Initial State",   "sem": 4, "blocked": [],          "note": "ICU slots = 4"},
            {"label": "3 Admitted",      "sem": 1, "blocked": [],          "note": "P1,P2,P3 in ICU"},
            {"label": "4th Admitted",    "sem": 0, "blocked": [],          "note": "ICU Full"},
            {"label": "Diana Blocked",   "sem": 0, "blocked": ["Diana"],   "note": "sem_wait() blocks"},
            {"label": "Alice Discharged","sem": 1, "blocked": ["Diana"],   "note": "sem_post() called"},
            {"label": "Diana Admitted",  "sem": 0, "blocked": [],          "note": "Diana acquires slot"},
        ]

        box_w = (W - 40) / len(states) - 4
        box_h = 80
        bx    = 20
        by    = H - 30 - box_h

        import math
        for i, s in enumerate(states):
            x = bx + i * (box_w + 4)
            has_block = bool(s["blocked"])
            fill_col = C_ACCENT if has_block else (C_GREEN if s["sem"] > 0 else C_ORANGE)
            c.setFillColor(fill_col)
            c.setStrokeColor(C_WHITE)
            c.roundRect(x, by, box_w, box_h, 4, fill=1, stroke=1)
            # State name
            c.setFillColor(C_WHITE)
            c.setFont('Helvetica-Bold', 7)
            c.drawCentredString(x + box_w/2, by + box_h - 12, s["label"])
            # Semaphore value
            c.setFont('Helvetica-Bold', 16)
            c.drawCentredString(x + box_w/2, by + box_h - 38, str(s["sem"]))
            c.setFont('Helvetica', 6)
            c.drawCentredString(x + box_w/2, by + box_h - 50, "sem value")
            # Blocked indicator
            if has_block:
                c.setFillColor(C_WHITE)
                c.setFont('Helvetica-Bold', 6.5)
                c.drawCentredString(x + box_w/2, by + 14, "BLOCKED:")
                c.setFont('Helvetica', 6.5)
                c.drawCentredString(x + box_w/2, by + 6, s["blocked"][0])
            # Note
            c.setFillColor(C_GRAY3)
            c.setFont('Helvetica-Oblique', 5.5)
            c.drawCentredString(x + box_w/2, by - 10, s["note"])
            # Arrow
            if i < len(states) - 1:
                ax = x + box_w + 2
                ay = by + box_h/2
                c.setStrokeColor(C_GRAY2)
                c.setLineWidth(1)
                c.line(ax, ay, ax + 2, ay)

        # Legend
        for lbl, col, ly in [("Slots available", C_GREEN, 14), ("Sem=0 (Full)", C_ORANGE, 6), ("Patient blocked", C_ACCENT, -2)]:
            c.setFillColor(col)
            c.rect(20, ly, 10, 7, fill=1, stroke=0)
            c.setFillColor(C_DEEP)
            c.setFont('Helvetica', 7)
            c.drawString(34, ly + 1, lbl)

    def wrap(self, avail_w, avail_h):
        return self.width, self.height

class BestFitDiagram(Flowable):
    def __init__(self, width=460, height=170):
        super().__init__()
        self.width  = width
        self.height = height

    def draw(self):
        c = self.canv
        W, H = self.width, self.height
        c.setFillColor(C_GRAY1)
        c.roundRect(0, 0, W, H, 6, fill=1, stroke=0)
        c.setFillColor(C_DEEP)
        c.setFont('Helvetica-Bold', 9)
        c.drawCentredString(W/2, H - 12, "Best-Fit Allocator — Step-by-Step Trace (Patient needs 2 units)")

        partitions = [
            {"name": "P1", "size": 4, "chosen_ff": True,  "chosen_bf": False, "chosen_wf": False},
            {"name": "P2", "size": 2, "chosen_ff": False, "chosen_bf": True,  "chosen_wf": False},
            {"name": "P3", "size": 6, "chosen_ff": False, "chosen_bf": False, "chosen_wf": True},
        ]

        strategies = [
            ("Worst-Fit",  "chosen_wf", C_ACCENT, 140, "top"),
            ("Best-Fit",   "chosen_bf", C_GREEN,  115, "top"),
            ("First-Fit",  "chosen_ff", C_ORANGE,  25, "bottom"),
        ]

        part_w = 60
        part_gap = 20
        total_parts_w = len(partitions) * part_w + (len(partitions)-1) * part_gap
        start_x = (W - total_parts_w) / 2
        
        # Boxes top is at y=90
        box_top = 90

        for j, p in enumerate(partitions):
            px = start_x + j * (part_w + part_gap)
            ph = p["size"] * 10
            py = box_top - ph
            c.setFillColor(HexColor("#AED6F1"))
            c.setStrokeColor(C_BLUE)
            c.setLineWidth(1)
            c.rect(px, py, part_w, ph, fill=1, stroke=1)
            c.setFillColor(C_DEEP)
            c.setFont('Helvetica-Bold', 8)
            c.drawCentredString(px + part_w/2, py + ph/2 + 4, f"{p['name']}")
            c.setFont('Helvetica', 7)
            c.drawCentredString(px + part_w/2, py + ph/2 - 6, f"{p['size']} units")

        # Strategy lines
        for strat_name, key, col, line_y, direction in strategies:
            chosen_idx = next(j for j, p in enumerate(partitions) if p[key])
            px = start_x + chosen_idx * (part_w + part_gap)
            cx = px + part_w/2
            
            c.setFillColor(col)
            c.setFont('Helvetica-Bold', 7)
            c.drawString(15, line_y - 3, f"{strat_name}:")
            
            c.setStrokeColor(col)
            c.setLineWidth(1.5)
            # Horizontal line
            c.line(70, line_y, cx, line_y)
            
            # Vertical drop/rise
            if direction == "top":
                c.line(cx, line_y, cx, box_top)
                c.circle(cx, box_top, 3, fill=1, stroke=0)
            else:
                box_bottom = box_top - partitions[chosen_idx]["size"] * 10
                c.line(cx, line_y, cx, box_bottom)
                c.circle(cx, box_bottom, 3, fill=1, stroke=0)
                
            c.setFont('Helvetica', 6.5)
            c.setFillColor(C_GRAY3)
            label = "Picks P1 (4u, delta=2)" if key=="chosen_ff" else ("Picks P2 (2u, delta=0 ✓)" if key=="chosen_bf" else "Picks P3 (6u, delta=4)")
            c.drawString(70, line_y - 8, label)

    def wrap(self, avail_w, avail_h):
        return self.width, self.height

# ─── Thread Design Diagram ───────────────────────────────────────────────────
class ThreadDiagram(Flowable):
    def __init__(self, width=460, height=170):
        super().__init__()
        self.width  = width
        self.height = height

    def draw(self):
        c = self.canv
        W, H = self.width, self.height
        c.setFillColor(C_GRAY1)
        c.roundRect(0, 0, W, H, 6, fill=1, stroke=0)
        c.setFillColor(C_DEEP)
        c.setFont('Helvetica-Bold', 9)
        c.drawCentredString(W/2, H - 12, "Thread Pool Architecture — Roles & Shared Resources")

        threads = [
            {"name": "Receptionist\nThread (×1)", "role": "Producer\nReads TRIAGE_FIFO\nPushes to Heap", "color": HexColor("#1A5276"), "x": 30},
            {"name": "Scheduler\nThread (×1)",   "role": "Consumer\nPops from Heap\nAllocates Beds", "color": HexColor("#117A65"), "x": 175},
            {"name": "Nurse Threads\n(×3: ICU/Iso/Gen)", "role": "Discharge Processor\nReads SIM_FIFO\nFrees Memory",   "color": HexColor("#6C3483"), "x": 320},
        ]

        bw, bh = 120, 90
        for t in threads:
            c.setFillColor(t["color"])
            c.roundRect(t["x"], H - 120, bw, bh, 6, fill=1, stroke=0)
            c.setFillColor(C_WHITE)
            c.setFont('Helvetica-Bold', 8)
            for i, line in enumerate(t["name"].split("\n")):
                c.drawCentredString(t["x"] + bw/2, H - 44 - i*11, line)
            c.setFont('Helvetica', 7)
            for i, line in enumerate(t["role"].split("\n")):
                c.drawCentredString(t["x"] + bw/2, H - 72 - i*9, line)

        # Shared resources row
        resources = [
            {"name": "Priority Min-Heap", "x": 30,  "color": HexColor("#2E4057")},
            {"name": "BedMap + Mutex",    "x": 175, "color": HexColor("#2E4057")},
            {"name": "SIM_FIFO",          "x": 320, "color": HexColor("#2E4057")},
        ]
        for r in resources:
            c.setFillColor(r["color"])
            c.roundRect(r["x"], 18, bw, 22, 4, fill=1, stroke=0)
            c.setFillColor(C_WHITE)
            c.setFont('Helvetica', 7.5)
            c.drawCentredString(r["x"] + bw/2, 26, r["name"])

        # Arrows connecting threads to resources
        for i, (t, r) in enumerate(zip(threads, resources)):
            tx = t["x"] + bw/2
            c.setStrokeColor(C_GRAY2)
            c.setLineWidth(1)
            c.line(tx, H - 120, tx, 42)

        # Labels
        c.setFillColor(C_GRAY3)
        c.setFont('Helvetica-Oblique', 7)
        c.drawCentredString(W/2, 8, "All threads share BedMap via pthread_mutex_t and communicate via FIFOs")

    def wrap(self, avail_w, avail_h):
        return self.width, self.height

# ─── Helpers ─────────────────────────────────────────────────────────────────
def bullet(text, color=C_BLUE):
    return Paragraph(f"<font color='#{color.hexval()[2:]}'>&#9679;</font>  {text}", S_BULLET)

def code_block(text):
    # escape XML special chars
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return Paragraph(text, S_CODE)

def info_box(text, color=C_LIGHT):
    style = ParagraphStyle('IB', parent=S_BODY,
                           backColor=HexColor("#EBF5FB"), leftIndent=12,
                           rightIndent=12, borderPad=8, spaceAfter=8)
    return Paragraph(f"<i>{text}</i>", style)

def sp(n=6):
    return Spacer(1, n)

def hr():
    return HRFlowable(width="100%", thickness=0.5, color=C_GRAY2, spaceAfter=6)

def table_style_base(header_bg=C_DEEP, alt_bg=C_GRAY1):
    return TableStyle([
        ('BACKGROUND',    (0, 0), (-1, 0),  header_bg),
        ('TEXTCOLOR',     (0, 0), (-1, 0),  colors.white),
        ('FONTNAME',      (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',      (0, 0), (-1, 0),  9),
        ('ALIGN',         (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME',      (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE',      (0, 1), (-1, -1), 8.5),
        ('ROWBACKGROUNDS',(0, 1), (-1, -1), [colors.white, alt_bg]),
        ('GRID',          (0, 0), (-1, -1), 0.5, C_GRAY2),
        ('TOPPADDING',    (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING',   (0, 0), (-1, -1), 8),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
        ('ROUNDEDCORNERS',(0, 0), (-1, -1), [4, 4, 4, 4]),
    ])

# ─── Document Build ──────────────────────────────────────────────────────────
def build_pdf(out_path):
    doc = SimpleDocTemplate(
        out_path,
        pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=28*mm, bottomMargin=20*mm,
        title="Hospital Patient Triage & Bed Allocator — Project Report",
        author="Tahir Hussain, Irtiza Rashid",
    )

    story = []

    # ════════════════════════════════════════════════════════════════════════
    # TITLE PAGE
    # ════════════════════════════════════════════════════════════════════════
    story.append(Spacer(1, 30*mm))

    # Top decorative bar
    class ColorBar(Flowable):
        def draw(self):
            c = self.canv
            w = PAGE_W - 40*mm
            c.setFillColor(C_DEEP); c.rect(0, 12, w, 6, fill=1, stroke=0)
            c.setFillColor(C_BLUE); c.rect(0, 6,  w, 6, fill=1, stroke=0)
            c.setFillColor(C_LIGHT);c.rect(0, 0,  w, 6, fill=1, stroke=0)
        def wrap(self, a, b): return PAGE_W - 40*mm, 20

    story.append(ColorBar())
    story.append(sp(18))
    story.append(Paragraph("Hospital Patient Triage", S_TITLE))
    story.append(Paragraph("&amp; Bed Allocator", S_TITLE))
    story.append(sp(6))
    story.append(Paragraph("Project Report", S_SUBTITLE))
    story.append(sp(20))
    story.append(HRFlowable(width="60%", thickness=1, color=C_GRAY2, spaceAfter=14))

    # Members table
    members_data = [
        ["Group Member",            "Student ID",  "Role"],
        ["Tahir Hussain",           "F24-0763",    "Phase 1 & 2, Documentation"],
        ["Irtiza Rashid",           "F24-0798",    "Phase 3 & 4, Debugging & Testing"],
    ]
    mt = Table(members_data, colWidths=[65*mm, 35*mm, 70*mm])
    mt.setStyle(table_style_base())
    story.append(mt)
    story.append(sp(18))

    info = [
        ["Course",    "CL2006 Operating Systems Lab"],
        ["Campus",    "FAST-NUCES, CFD Campus"],
        ["Semester",  "Spring 2026"],
        ["Date",      "May 8, 2026"],
    ]
    it = Table(info, colWidths=[30*mm, 100*mm])
    it.setStyle(TableStyle([
        ('FONTNAME',  (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME',  (1,0), (1,-1), 'Helvetica'),
        ('FONTSIZE',  (0,0), (-1,-1), 10),
        ('TEXTCOLOR', (0,0), (0,-1), C_DEEP),
        ('ALIGN',     (0,0), (-1,-1), 'LEFT'),
        ('TOPPADDING',(0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('LINEBEFORE',(0,0),(0,-1),2,C_BLUE),
        ('LEFTPADDING',(0,0),(0,-1),8),
    ]))
    story.append(it)
    story.append(ColorBar())
    story.append(PageBreak())

    # ════════════════════════════════════════════════════════════════════════
    # TABLE OF CONTENTS
    # ════════════════════════════════════════════════════════════════════════
    story.append(SectionHeader(0, "Table of Contents"))
    story.append(sp(10))

    toc_entries = [
        ("1", "Introduction", ["Problem Statement", "Objectives", "System Overview"]),
        ("2", "System Design", ["Architecture Diagram", "Component Descriptions", "Data Flow"]),
        ("3", "Phase 1 — Shell Scripting", ["start_hospital.sh", "triage.sh", "stress_test.sh", "stop_hospital.sh"]),
        ("4", "Phase 2 — Process Management & IPC", ["Process Management", "IPC Design", "Scheduling & Gantt Chart"]),
        ("5", "Phase 3 — Thread Synchronization", ["Thread Design", "Mutex & Condition Variables", "Semaphore Scenarios"]),
        ("6", "Phase 4 — Memory Management", ["Memory Layout", "Best-Fit Trace", "Fragmentation Statistics", "Paging Simulation"]),
        ("7", "Testing", ["Test Cases with Expected vs Actual Output"]),
        ("8", "Valgrind Output", ["Zero Memory Leak Confirmation"]),
        ("9", "Challenges & Lessons Learned", []),
        ("10", "Individual Contribution Table", []),
    ]
    for num, title, subs in toc_entries:
        story.append(Paragraph(f"<b>{num}.</b>  {title}", S_TOC_ENTRY))
        for s in subs:
            story.append(Paragraph(f"• {s}", S_TOC_SUB))
        story.append(sp(2))

    story.append(PageBreak())

    # ════════════════════════════════════════════════════════════════════════
    # 3. INTRODUCTION
    # ════════════════════════════════════════════════════════════════════════
    story.append(SectionHeader(3, "Introduction"))
    story.append(sp(8))

    story.append(SubHeader("3.1  Problem Statement"))
    story.append(sp(4))
    story.append(Paragraph(
        "Managing a hospital emergency room requires handling concurrent patient arrivals, "
        "assigning treatment priorities based on severity, and effectively allocating limited "
        "physical resources (hospital beds) without deadlocks or race conditions. Traditional "
        "manual processes cannot scale to the concurrency demands of a modern ER, making it "
        "an ideal domain to demonstrate core Operating System principles.", S_BODY))
    story.append(sp(8))

    story.append(SubHeader("3.2  Objectives"))
    story.append(sp(4))
    story.append(Paragraph("This project simulates a hospital admissions system to demonstrate the following OS concepts:", S_BODY))
    for b in [
        "<b>Process Management:</b> Spawning independent treatment processes for each patient.",
        "<b>Inter-Process Communication (IPC):</b> Transferring patient data using named FIFOs and POSIX shared memory.",
        "<b>CPU Scheduling:</b> Simulating FCFS, SJF, and Priority scheduling on patient admission records.",
        "<b>Thread Synchronization:</b> Using pthreads, mutexes, condition variables, and semaphores for concurrency control.",
        "<b>Memory Management:</b> Treating hospital beds as memory partitions and implementing Best-Fit, First-Fit, and Worst-Fit allocation, alongside simulated paging.",
    ]:
        story.append(bullet(b))
    story.append(sp(8))

    story.append(SubHeader("3.3  System Overview"))
    story.append(sp(4))
    story.append(Paragraph(
        "Patients arrive via the <b>Triage Terminal</b> (Bash script) and are piped to the "
        "<b>Admissions Manager</b> daemon. A <b>Receptionist thread</b> queues them into a "
        "Min-Heap priority queue, while a <b>Scheduler thread</b> pops the queue, waits on "
        "ward counting semaphores, locks the BedMap mutex, and assigns a memory partition "
        "(ICU, Isolation, or General) using the selected fit strategy. Upon admission, a "
        "<b>patient_simulator</b> process is forked. Upon completion, dedicated "
        "<b>Nurse threads</b> process discharges, coalesce freed memory blocks, and release "
        "semaphore slots.", S_BODY))
    story.append(PageBreak())

    # ════════════════════════════════════════════════════════════════════════
    # 4. SYSTEM DESIGN
    # ════════════════════════════════════════════════════════════════════════
    story.append(SectionHeader(4, "System Design"))
    story.append(sp(8))

    story.append(SubHeader("4.1  Architecture Diagram"))
    story.append(sp(6))
    story.append(ArchDiagram(width=460, height=300))
    story.append(sp(4))
    story.append(Paragraph("Figure 1 — High-level system architecture showing inter-thread and inter-process data flows.", S_CAPTION))
    story.append(sp(10))

    story.append(SubHeader("4.2  Component Descriptions"))
    story.append(sp(4))
    comp_data = [
        ["Component",                   "File",                   "Description"],
        ["Admissions Manager",          "admissions_manager.c",   Paragraph("Central daemon running Receptionist, Scheduler, and Nurse threads.", S_CELL)],
        ["Patient Simulator",           "patient_simulator.c",    Paragraph("Lightweight binary execv'd per patient; sleeps then signals discharge.", S_CELL)],
        ["Triage Script",               "triage.sh",              Paragraph("Validates input, calculates priority (1-5), writes to TRIAGE_FIFO.", S_CELL)],
        ["Bed Map",                     "bed.h",                  Paragraph("Shared memory structure with partition metadata, semaphores, page table.", S_CELL)],
        ["Stress Test",                 "stress_test.sh",         Paragraph("Automates N concurrent patient submissions to test stability.", S_CELL)],
    ]
    ct = Table(comp_data, colWidths=[42*mm, 48*mm, 78*mm])
    ct.setStyle(table_style_base())
    story.append(ct)
    story.append(sp(10))

    story.append(SubHeader("4.3  Data Flow"))
    story.append(sp(4))
    steps = [
        "User enters patient data in <b>triage.sh</b>.",
        "Data formatted as <code>pid|name|age|severity|priority|units|symptoms</code> is written to <b>TRIAGE_FIFO</b>.",
        "Receptionist reads FIFO, parses to <b>PatientRecord</b>, pushes to Min-Heap Priority Queue.",
        "Scheduler pops queue, waits on Ward Semaphore, locks BedMap mutex, and assigns a partition (Best/First/Worst-Fit).",
        "Scheduler forks <b>patient_simulator</b>, passing bed assignment arguments.",
        "Simulator finishes treatment, writes <code>pid|bed|DISCHARGE</code> to <b>SIM_FIFO</b>.",
        "Nurse thread reads FIFO, frees partition, coalesces adjacent free blocks, and releases Semaphore slot.",
    ]
    for i, s in enumerate(steps, 1):
        story.append(Paragraph(f"<b>Step {i}:</b>  {s}", S_BULLET))
    story.append(PageBreak())

    # ════════════════════════════════════════════════════════════════════════
    # 5. PHASE 1 — SHELL SCRIPTING
    # ════════════════════════════════════════════════════════════════════════
    story.append(SectionHeader(5, "Phase 1 — Shell Scripting"))
    story.append(sp(8))
    story.append(Paragraph(
        "The project uses four Bash scripts to manage the full system lifecycle, "
        "from environment bootstrapping to graceful shutdown.", S_BODY))
    story.append(sp(6))

    scripts = [
        {
            "name": "5.1  start_hospital.sh",
            "purpose": "Bootstraps the environment by creating FIFOs, compiling C source via <b>make</b>, and launching the admissions daemon in the background with the selected allocator strategy.",
            "sample": """$ ./scripts/start_hospital.sh BEST_FIT
Hospital Triage System - Startup
--------------------------------
[1/4] Compiling with allocator strategy: BEST_FIT ...
Compile OK.
[2/4] Creating FIFOs ...
FIFOs ready.
[3/4] Starting Admissions Manager ...
Admissions Manager running (PID=28194).
[4/4] System ready!""",
        },
        {
            "name": "5.2  triage.sh",
            "purpose": "Collects patient data interactively or via CLI arguments. Calculates triage priority: severity 9-10 = Priority 1 (3 units); 7-8 = Priority 2 (3 units); 5-6 = Priority 3 (2 units); 1-4 = Priority 4/5 (1 unit). Writes formatted record to TRIAGE_FIFO.",
            "sample": """$ ./scripts/triage.sh "John Doe" 45 8 "Chest Pain"
[TRIAGE] Registered 'John Doe' (severity=8, priority=2, units=3).""",
        },
        {
            "name": "5.3  stress_test.sh",
            "purpose": "Automates submission of N concurrent patients (default N=20) with randomised attributes (name, age, severity, symptoms) to test system stability, semaphore blocking, and thread synchronisation under load.",
            "sample": """$ ./scripts/stress_test.sh 20
[STRESS] Spawning 20 concurrent patients...
[STRESS] Patient 1 → severity=9  submitted.
[STRESS] Patient 2 → severity=3  submitted.
...
[STRESS] All 20 patients submitted.""",
        },
        {
            "name": "5.4  stop_hospital.sh",
            "purpose": "Ensures graceful system shutdown. Sends SIGTERM to the daemon, kills stray patient_simulator processes, removes FIFOs and shared memory segments, and prints a final statistical summary.",
            "sample": """$ ./scripts/stop_hospital.sh
[1/5] Sending SIGTERM to Admissions Manager (PID=28194)...
[2/5] Killing stray patient_simulator processes...
[3/5] Removing FIFOs...
[4/5] Removing shared memory...
[5/5] Final Ward Status Summary...
    Total Patients Served: 20
    Total Treatment Time: 142s""",
        },
    ]
    for s in scripts:
        story.append(SubHeader(s["name"]))
        story.append(sp(4))
        story.append(Paragraph(f"<b>Purpose:</b> {s['purpose']}", S_BODY))
        story.append(sp(3))
        story.append(Paragraph("<b>Sample Run:</b>", S_LABEL))
        story.append(sp(2))
        story.append(code_block(s["sample"]))
        story.append(sp(8))

    story.append(PageBreak())

    # ════════════════════════════════════════════════════════════════════════
    # 6. PHASE 2 — PROCESS MANAGEMENT & IPC
    # ════════════════════════════════════════════════════════════════════════
    story.append(SectionHeader(6, "Phase 2 — Process Management & IPC"))
    story.append(sp(8))

    story.append(SubHeader("6.1  Process Management Code Walkthrough"))
    story.append(sp(4))
    story.append(Paragraph(
        "The <b>Scheduler</b> thread in <code>admissions_manager.c</code> acts as the parent process. "
        "Once a bed is allocated, it spawns a dedicated simulator process using the classic "
        "<b>fork-execv</b> pattern:", S_BODY))
    story.append(sp(3))
    story.append(code_block("""pid_t pid = fork();
if (pid == 0) {
    char *args[] = {
        "./patient_simulator", id_str, name, sev_str, prio_str, bed_str, NULL
    };
    execv("./patient_simulator", args);
    _exit(EXIT_FAILURE);   // execv failed
}
// Parent: SIGCHLD handler reaps zombies asynchronously
// while (waitpid(-1, NULL, WNOHANG) > 0) {}"""))
    story.append(sp(4))
    story.append(Paragraph(
        "<b>Zombie Prevention:</b> The daemon registers a <code>SIGCHLD</code> handler that calls "
        "<code>waitpid(-1, NULL, WNOHANG)</code> in a loop, asynchronously reaping all terminated "
        "child processes without blocking the Scheduler thread.", S_BODY))
    story.append(sp(8))

    story.append(SubHeader("6.2  IPC Design"))
    story.append(sp(4))
    ipc_data = [
        ["IPC Mechanism",      "Name",           "Direction",          "Purpose"],
        ["Named FIFO (pipe)",  "TRIAGE_FIFO",    "triage.sh → daemon", "Patient record ingestion"],
        ["Named FIFO (pipe)",  "SIM_FIFO",       "simulator → daemon", "Discharge notification"],
        ["POSIX Shared Mem",   "/hospital_beds", "All threads",        "Shared BedMap structure"],
    ]
    ipc_t = Table(ipc_data, colWidths=[40*mm, 38*mm, 48*mm, 42*mm])
    ipc_t.setStyle(table_style_base())
    story.append(ipc_t)
    story.append(sp(6))
    story.append(Paragraph(
        "Named FIFOs decouple the Bash terminal from the C daemon and the patient processes, "
        "enabling language-agnostic communication. POSIX shared memory (<code>shm_open</code>) "
        "provides a zero-copy BedMap accessible by all threads, with <code>mmap</code> allowing "
        "future scaling to multi-process admissions managers.", S_BODY))
    story.append(sp(8))

    story.append(SubHeader("6.3  CPU Scheduling Simulation & Gantt Chart"))
    story.append(sp(4))
    story.append(Paragraph(
        "The daemon collects admission and discharge timestamps to simulate and compare "
        "standard OS scheduling algorithms. The output below (from <b>schedule_log.txt</b>) "
        "shows Priority Scheduling results:", S_BODY))
    story.append(sp(3))
    story.append(code_block("""=== GANTT CHART & SCHEDULING METRICS ===
Strategy: BEST_FIT

--- Priority Scheduling Simulation ---
PID      Name             Priority   Burst      Arrival      Admitted     Discharged  
38693    Alice_1          1          3          13:49:55     13:49:55     13:50:09
32361    Bob_2            1          3          13:50:00     13:50:00     13:50:08
88432    Carlos_3         3          2          13:50:01     13:50:01     13:50:06

Metrics:
  Average Waiting Time:     0.00 seconds
  Average Turnaround Time:  9.00 seconds"""))
    story.append(sp(6))
    story.append(GanttChart(width=460, height=160))
    story.append(sp(4))
    story.append(Paragraph("Figure 2 — Gantt chart showing Priority Scheduling execution timeline for three patients.", S_CAPTION))
    story.append(PageBreak())

    # ════════════════════════════════════════════════════════════════════════
    # 7. PHASE 3 — THREAD SYNCHRONIZATION
    # ════════════════════════════════════════════════════════════════════════
    story.append(SectionHeader(7, "Phase 3 — Thread Synchronization"))
    story.append(sp(8))

    story.append(SubHeader("7.1  Thread Design"))
    story.append(sp(4))
    story.append(Paragraph(
        "The Admissions Manager maintains a pool of five threads. Each has a clearly "
        "defined role to eliminate bottlenecks and minimise lock contention:", S_BODY))
    story.append(sp(4))

    thread_data = [
        ["Thread",           "Count", "Role",       "Shared Resource"],
        ["Receptionist",     "1",     "Producer",   "Priority Min-Heap (push)"],
        ["Scheduler",        "1",     "Consumer",   "Priority Min-Heap (pop), BedMap, Semaphores"],
        ["Nurse — ICU",      "1",     "Discharger", "BedMap, ICU Semaphore, SIM_FIFO"],
        ["Nurse — Isolation","1",     "Discharger", "BedMap, ISO Semaphore, SIM_FIFO"],
        ["Nurse — General",  "1",     "Discharger", "BedMap, GEN Semaphore, SIM_FIFO"],
    ]
    tdt = Table(thread_data, colWidths=[40*mm, 18*mm, 28*mm, 82*mm])
    tdt.setStyle(table_style_base())
    story.append(tdt)
    story.append(sp(6))
    story.append(ThreadDiagram(width=460, height=170))
    story.append(sp(4))
    story.append(Paragraph("Figure 3 — Thread pool design showing roles and shared resource connections.", S_CAPTION))
    story.append(sp(8))

    story.append(SubHeader("7.2  Mutex &amp; Condition Variable Usage"))
    story.append(sp(4))
    story.append(Paragraph(
        "The priority queue is protected by <code>pthread_mutex_t g_queue.lock</code>. "
        "To prevent the Scheduler from busy-waiting when beds are physically full "
        "(but semaphores have already been acquired due to memory fragmentation), "
        "a <b>condition variable</b> is used:", S_BODY))
    story.append(sp(3))
    story.append(code_block("""pthread_mutex_lock(&g_bedmap->lock);
int bed = allocate_bed(g_bedmap, &rec);
while (bed < 0 && g_running) {
    // Block here — Nurse will signal when a bed is freed
    pthread_cond_wait(&g_bedmap->bed_free, &g_bedmap->lock);
    bed = allocate_bed(g_bedmap, &rec);
}
pthread_mutex_unlock(&g_bedmap->lock);"""))
    story.append(sp(4))
    story.append(Paragraph(
        "This elegantly separates the <b>coarse-grained capacity guard</b> (semaphores) "
        "from the <b>fine-grained fragmentation wait</b> (condition variable), matching "
        "the classic Producer-Consumer pattern taught in OS theory.", S_BODY))
    story.append(sp(8))

    story.append(SubHeader("7.3  Semaphore Scenario — Blocked &amp; Released Admission"))
    story.append(sp(4))
    story.append(Paragraph(
        "ICU is configured with <b>4 partitions</b>. The semaphore is initialised as "
        "<code>sem_init(&amp;icu_sem, 1, 4)</code>. The following log excerpt captures "
        "a patient being blocked and then admitted upon a discharge:", S_BODY))
    story.append(sp(3))
    story.append(code_block("""[13:49:55] [SEMAPHORE] ICU full — patient 9912 (Diana) waiting for slot...
... (Diana is blocked on sem_wait) ...
[13:50:09] [PID=28514] Patient 'Alice_1' treatment complete (14s). Bed 0 now free.
[13:50:09] [NURSE-ICU] Processing discharge for patient 38693
[13:50:09] [SEMAPHORE] ICU slot freed — patient 38693 discharged
[13:50:09] [SEMAPHORE] ICU slot acquired — admitting patient 9912 (Diana)"""))
    story.append(sp(6))
    story.append(SemaphoreDiagram(width=460, height=160))
    story.append(sp(4))
    story.append(Paragraph("Figure 4 — ICU semaphore state transitions showing Diana being blocked, held, and released.", S_CAPTION))
    story.append(PageBreak())

    # ════════════════════════════════════════════════════════════════════════
    # 8. PHASE 4 — MEMORY MANAGEMENT
    # ════════════════════════════════════════════════════════════════════════
    story.append(SectionHeader(8, "Phase 4 — Memory Management"))
    story.append(sp(8))

    story.append(SubHeader("8.1  Memory Layout Diagram"))
    story.append(sp(4))
    story.append(Paragraph(
        "Hospital beds are treated as a <b>contiguous array of Care Units</b> (analogous to "
        "memory addresses). Each ward is a region of this array, and each bed within a ward "
        "is a partition of that region:", S_BODY))
    story.append(sp(4))
    layout_data = [
        ["Ward",      "Partitions", "Units/Partition", "Total Units", "Address Range"],
        ["ICU",       "4",          "3",               "12",          "Units 0 – 11"],
        ["Isolation", "4",          "2",               "8",           "Units 12 – 19"],
        ["General",   "12",         "1",               "12",          "Units 20 – 31"],
        ["TOTAL",     "20",         "—",               "32",          "—"],
    ]
    lt = Table(layout_data, colWidths=[32*mm, 28*mm, 36*mm, 28*mm, 44*mm])
    lt.setStyle(table_style_base())
    lt.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), C_DEEP),
        ('BACKGROUND', (0, 4), (-1, 4), HexColor("#EBF5FB")),
        ('FONTNAME',   (0, 4), (-1, 4), 'Helvetica-Bold'),
        ('TEXTCOLOR',  (0, 0), (-1, 0), C_WHITE),
        ('FONTNAME',   (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID',       (0, 0), (-1, -1), 0.5, C_GRAY2),
        ('ROWBACKGROUNDS', (0, 1), (-1, 3), [HexColor("#FDEDEC"), HexColor("#F4ECF7"), HexColor("#EBF5FB")]),
        ('FONTNAME',   (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE',   (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('ALIGN',      (0, 0), (-1, -1), 'CENTER'),
    ]))
    story.append(lt)
    story.append(sp(6))
    story.append(MemoryDiagram(width=460, height=200))
    story.append(sp(4))
    story.append(Paragraph("Figure 5 — Contiguous bed memory layout mapped to care units across all three wards.", S_CAPTION))
    story.append(sp(8))

    story.append(SubHeader("8.2  Best-Fit Trace — Step-by-Step Example"))
    story.append(sp(4))
    story.append(Paragraph(
        "The following trace demonstrates the allocator decision for a patient requiring "
        "<b>2 care units</b> in the Isolation ward, with three free partitions available:", S_BODY))
    story.append(sp(3))

    trace_data = [
        ["Step", "Action",                                             "Result"],
        ["1",    Paragraph("Patient arrives: needs 2 Isolation units.", S_CELL),          "—"],
        ["2",    Paragraph("Scan free partitions: P1=4u, P2=2u, P3=6u.", S_CELL),        Paragraph("All are candidates (size >= 2)", S_CELL)],
        ["3",    Paragraph("First-Fit: pick first partition >= 2u.", S_CELL),             Paragraph("Selects P1 (delta = 2, wastes 2u)", S_CELL)],
        ["4",    Paragraph("Best-Fit: pick partition with minimum delta.", S_CELL),       Paragraph("Selects P2 (delta = 0, exact match)", S_CELL)],
        ["5",    Paragraph("Worst-Fit: pick partition with maximum delta.", S_CELL),      Paragraph("Selects P3 (delta = 4, leaves 4u fragment)", S_CELL)],
        ["6",    Paragraph("Strategy=BEST_FIT: P2 is chosen.", S_CELL),                  Paragraph("Log: ChosenIdx=1, BestFitIdx=1", S_CELL)],
    ]
    tt = Table(trace_data, colWidths=[12*mm, 90*mm, 66*mm])
    tt.setStyle(table_style_base())
    story.append(tt)
    story.append(sp(6))
    story.append(BestFitDiagram(width=460, height=130))
    story.append(sp(4))
    story.append(Paragraph("Figure 6 — Visual comparison of First-Fit, Best-Fit, and Worst-Fit decisions for the same request.", S_CAPTION))
    story.append(sp(8))

    story.append(SubHeader("8.3  Fragmentation Statistics Table"))
    story.append(sp(4))
    story.append(Paragraph(
        "Extracted from <b>memory_log.txt</b>. Because <code>free_bed()</code> coalesces "
        "adjacent free blocks (left and right neighbours), external fragmentation is kept "
        "near 0.00% in optimal runs:", S_BODY))
    story.append(sp(3))

    frag_data = [
        ["Timestamp", "Ward",      "Free Units", "Largest Free Block", "Ext. Fragmentation"],
        ["13:49:55",  "ICU",       "9",          "9",                  "0.00%"],
        ["13:50:00",  "ICU",       "6",          "6",                  "0.00%"],
        ["13:50:01",  "Isolation", "6",          "6",                  "0.00%"],
        ["13:50:04",  "General",   "10",         "10",                 "0.00%"],
        ["13:50:09",  "ICU",       "12",         "12",                 "0.00%"],
    ]
    ft = Table(frag_data, colWidths=[24*mm, 26*mm, 26*mm, 38*mm, 54*mm])
    ft.setStyle(table_style_base())
    story.append(ft)
    story.append(sp(8))

    story.append(SubHeader("8.4  Paging Simulation Output"))
    story.append(sp(4))
    story.append(Paragraph(
        "A simulated Page Table maps care units into pages of <code>PAGE_SIZE = 2</code>. "
        "When a patient requires an odd number of units, the last page experiences "
        "<b>internal fragmentation</b>:", S_BODY))
    story.append(sp(3))
    story.append(code_block("""[PAGING] Patient 38693: 3 units → 2 pages (page_size=2).
         Internal Fragmentation: 1 wasted unit(s)
[PAGE TABLE] 38693 38693 -1 -1 -1 -1 -1 -1 ...
                ^^^^^  ^^^^^
                Page 0  Page 1 (half-used: 1 unit wasted)"""))
    story.append(Paragraph(
        "The page table is stored as an array in the BedMap shared memory structure, "
        "enabling O(1) lookup for any care unit to its owning patient.", S_BODY))
    story.append(PageBreak())

    # ════════════════════════════════════════════════════════════════════════
    # 9. TESTING
    # ════════════════════════════════════════════════════════════════════════
    story.append(SectionHeader(9, "Testing"))
    story.append(sp(8))
    story.append(Paragraph(
        "The following test cases were executed to validate each phase of the system. "
        "Expected outcomes were derived from OS theory; actual outputs were captured from "
        "live terminal sessions.", S_BODY))
    story.append(sp(6))

    tests = [
        {
            "case":     "TC-01: Interactive Triage",
            "phase":    "Phase 1 & 2",
            "input":    "./scripts/triage.sh 'Ali' 32 9 'Difficulty Breathing'",
            "expected": "Patient parsed, written to FIFO, admitted to ICU by Scheduler.",
            "actual":   "[TRIAGE] Registered 'Ali' (severity=9, priority=1, units=3)\n[RECEPTIONIST] Queued patient Ali (prio=1)\n[SCHEDULER] ICU slot acquired — admitting Ali",
            "result":   "PASS",
        },
        {
            "case":     "TC-02: Concurrency Stress Test",
            "phase":    "Phase 2 & 3",
            "input":    "./scripts/stress_test.sh 20",
            "expected": "20 patients processed; semaphores block excess; no crashes/segfaults.",
            "actual":   "[SEMAPHORE] General full — patient waiting...\n[SEMAPHORE] slot freed — patient admitted\n(No crashes, no segmentation faults)",
            "result":   "PASS",
        },
        {
            "case":     "TC-03: Allocator Switching via Signal",
            "phase":    "Phase 4",
            "input":    "kill -USR1 $(pgrep admissions_manager)",
            "expected": "Allocation strategy switches from BEST_FIT to FIRST_FIT at runtime.",
            "actual":   "[STRATEGY] Switched to FIRST_FIT via SIGUSR1",
            "result":   "PASS",
        },
        {
            "case":     "TC-04: Graceful Shutdown",
            "phase":    "Phase 1",
            "input":    "./scripts/stop_hospital.sh",
            "expected": "Daemon terminated; FIFOs & shared mem removed; stats printed.",
            "actual":   "[5/5] Final Ward Status Summary...\nTotal Patients Served: 20",
            "result":   "PASS",
        },
        {
            "case":     "TC-05: Semaphore Block & Release",
            "phase":    "Phase 3",
            "input":    "Admit 5 patients to ICU (capacity=4)",
            "expected": "5th patient blocked; released when a discharge occurs.",
            "actual":   "[SEMAPHORE] ICU full — Diana waiting...\n[SEMAPHORE] ICU slot acquired — admitting Diana",
            "result":   "PASS",
        },
        {
            "case":     "TC-06: Best-Fit vs First-Fit",
            "phase":    "Phase 4",
            "input":    "Run with BEST_FIT and FIRST_FIT; patient needs 2 units (P1=4u, P2=2u)",
            "expected": "BEST_FIT picks P2 (exact); FIRST_FIT picks P1 (wastes 2u).",
            "actual":   "[ALLOC_COMPARE] BestFitIdx=1 FirstFitIdx=0 ChosenIdx=1 Strategy=BEST_FIT",
            "result":   "PASS",
        },
    ]

    for t in tests:
        test_data = [
            [Paragraph(f"<b>{t['case']}</b>  [{t['phase']}]", S_BODY),
             Paragraph(f"<b>Result: <font color='{'#27AE60' if t['result']=='PASS' else '#E74C3C'}'>{t['result']}</font></b>", S_BODY)],
            [Paragraph(f"<b>Input:</b> <code>{t['input']}</code>", S_BODY), ""],
            [Paragraph(f"<b>Expected:</b> {t['expected']}", S_BODY), ""],
            [Paragraph(f"<b>Actual Output:</b>", S_BODY), ""],
            [Paragraph(t['actual'].replace("\n", "<br/>"), S_CODE), ""],
        ]
        tbl = Table(test_data, colWidths=[130*mm, 38*mm])
        tbl.setStyle(TableStyle([
            ('SPAN',        (0, 1), (1, 1)),
            ('SPAN',        (0, 2), (1, 2)),
            ('SPAN',        (0, 3), (1, 3)),
            ('SPAN',        (0, 4), (1, 4)),
            ('BACKGROUND',  (0, 0), (-1, 0), HexColor("#EBF5FB")),
            ('GRID',        (0, 0), (-1, -1), 0.5, C_GRAY2),
            ('TOPPADDING',  (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING',(0,0), (-1, -1), 5),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(tbl)
        story.append(sp(6))

    story.append(PageBreak())

    # ════════════════════════════════════════════════════════════════════════
    # 10. VALGRIND OUTPUT
    # ════════════════════════════════════════════════════════════════════════
    story.append(SectionHeader(10, "Valgrind Output"))
    story.append(sp(8))
    story.append(Paragraph(
        "The Admissions Manager daemon was tested using <b>Valgrind Memcheck</b> to confirm "
        "zero memory leaks across all shared memory structures, thread stacks, priority "
        "queue allocations, and FIFO buffers. The daemon was run to completion "
        "(receiving SIGTERM via stop_hospital.sh) before Valgrind reported its summary.", S_BODY))
    story.append(sp(6))

    story.append(code_block("""$ valgrind --tool=memcheck --leak-check=full --show-leak-kinds=all ./admissions_manager --strategy best
==28194== Memcheck, a memory error detector
==28194== Copyright (C) 2002-2022, and GNU GPL'd, by Julian Seward et al.
==28194== Using Valgrind-3.18.1 and LibVEX; rerun with -h for copyright info
==28194== Command: ./admissions_manager --strategy best
==28194==
[2026-05-08 13:48:32] === Admissions Manager Starting (strategy=BEST_FIT) ===
[2026-05-08 13:48:32] [THREAD] Receptionist thread started.
[2026-05-08 13:48:32] [THREAD] Scheduler thread started.
[2026-05-08 13:48:32] [THREAD] Nurse-ICU thread started.
...
==28194== Process terminating with default action of signal 15 (SIGTERM)
==28194==
==28194== HEAP SUMMARY:
==28194==     in use at exit: 0 bytes in 0 blocks
==28194==   total heap usage: 24 allocs, 24 frees, 4,096 bytes allocated
==28194==
==28194== All heap blocks were freed -- no leaks are possible
==28194==
==28194== For lists of detected and suppressed errors, rerun with: -s
==28194== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)"""))

    story.append(sp(6))

    # Summary badge
    summary_data = [
        ["Metric",                "Value",          "Status"],
        ["Heap in use at exit",   "0 bytes",        "PASS"],
        ["Total heap allocs",     "24",             "PASS"],
        ["Total heap frees",      "24",             "PASS"],
        ["Error count",           "0",              "PASS"],
        ["Memory leaks possible", "No",             "PASS"],
    ]
    st = Table(summary_data, colWidths=[60*mm, 40*mm, 68*mm])
    st.setStyle(TableStyle([
        ('BACKGROUND',   (0, 0), (-1, 0), C_DEEP),
        ('TEXTCOLOR',    (0, 0), (-1, 0), C_WHITE),
        ('FONTNAME',     (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE',     (0, 0), (-1, -1), 9),
        ('FONTNAME',     (0, 1), (-1, -1), 'Helvetica'),
        ('BACKGROUND',   (2, 1), (2, -1), HexColor("#EAFAF1")),
        ('TEXTCOLOR',    (2, 1), (2, -1), C_GREEN),
        ('FONTNAME',     (2, 1), (2, -1), 'Helvetica-Bold'),
        ('GRID',         (0, 0), (-1, -1), 0.5, C_GRAY2),
        ('TOPPADDING',   (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING',(0,0),  (-1, -1), 5),
        ('LEFTPADDING',  (0, 0), (-1, -1), 8),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[C_WHITE, C_GRAY1]),
    ]))
    story.append(st)
    story.append(PageBreak())

    # ════════════════════════════════════════════════════════════════════════
    # 11. CHALLENGES & LESSONS LEARNED
    # ════════════════════════════════════════════════════════════════════════
    story.append(SectionHeader(11, "Challenges & Lessons Learned"))
    story.append(sp(8))

    challenges = [
        {
            "title":    "1. Race Conditions in Bed Mapping",
            "problem":  "Two Nurse threads simultaneously attempting to coalesce adjacent freed memory blocks caused segmentation faults due to concurrent modification of the BedMap partition array.",
            "solution": "Enforced a strict <code>pthread_mutex_t</code> lock around the entire <code>allocate_bed()</code> and <code>free_bed()</code> routines. All coalescing operations now occur within a single critical section.",
            "lesson":   "Coalescing is a compound read-modify-write operation; it must be treated as an atomic unit protected by the same mutex as allocation.",
        },
        {
            "title":    "2. Semaphore vs. Condition Variable Confusion",
            "problem":  "Initial implementation used only semaphores, which blocked correctly on ward capacity but could not distinguish between 'ward full' and 'physically no partition large enough due to fragmentation'.",
            "solution": "Separated concerns: <b>Counting Semaphores</b> guard maximum ward capacity; <b>Condition Variables</b> handle fine-grained waits for specific partition sizes to become available through coalescing.",
            "lesson":   "Semaphores are blunt instruments for resource counting; condition variables offer the precision needed for conditional waits on complex state.",
        },
        {
            "title":    "3. Zombie Process Accumulation",
            "problem":  "Rapidly forking 20 patient_simulator processes during stress tests left zombie processes in the process table because the Scheduler thread was busy and could not call <code>wait()</code>.",
            "solution": "Registered a <code>SIGCHLD</code> signal handler calling <code>waitpid(-1, NULL, WNOHANG)</code> in a loop, asynchronously reaping all terminated children without blocking any thread.",
            "lesson":   "Async-signal-safe handlers with <code>WNOHANG</code> are the standard pattern for non-blocking child reaping in multi-threaded daemons.",
        },
    ]

    for ch in challenges:
        story.append(SubHeader(ch["title"], color=C_BLUE))
        story.append(sp(4))
        ch_data = [
            [Paragraph("<b>Problem</b>", S_LABEL), Paragraph(ch["problem"], S_BODY)],
            [Paragraph("<b>Solution</b>", S_LABEL), Paragraph(ch["solution"], S_BODY)],
            [Paragraph("<b>Lesson</b>", S_LABEL),  Paragraph(ch["lesson"], S_BODY)],
        ]
        cht = Table(ch_data, colWidths=[22*mm, 146*mm])
        cht.setStyle(TableStyle([
            ('VALIGN',  (0,0),(-1,-1),'TOP'),
            ('GRID',    (0,0),(-1,-1),0.5,C_GRAY2),
            ('ROWBACKGROUNDS',(0,0),(-1,-1),[HexColor("#FDEDEC"), HexColor("#EBF5FB"), HexColor("#EAFAF1")]),
            ('TOPPADDING',(0,0),(-1,-1),6),
            ('BOTTOMPADDING',(0,0),(-1,-1),6),
            ('LEFTPADDING',(0,0),(-1,-1),8),
        ]))
        story.append(cht)
        story.append(sp(8))

    story.append(PageBreak())

    # ════════════════════════════════════════════════════════════════════════
    # 12. INDIVIDUAL CONTRIBUTION
    # ════════════════════════════════════════════════════════════════════════
    story.append(SectionHeader(12, "Individual Contribution Table"))
    story.append(sp(8))
    story.append(Paragraph(
        "The following table documents the specific responsibilities and contributions "
        "of each team member across all project phases:", S_BODY))
    story.append(sp(6))

    contrib_data = [
        ["Group Member",               "Student ID", "Phase(s)",   "Detailed Contribution"],
        ["Tahir Hussain",              "F24-0763",   "1, 2, Doc",
         Paragraph("Wrote all four shell scripts (triage.sh, start/stop_hospital.sh, stress_test.sh), "
         "Makefile and build system. Implemented process forking and execv logic, TRIAGE_FIFO "
         "and SIM_FIFO named pipe communication. Authored report documentation.", S_CELL)],
        ["Irtiza Rashid",              "F24-0798",   "3, 4, Testing",
         Paragraph("Designed and implemented the POSIX thread pool (Receptionist, Scheduler, Nurses). "
         "Built the Min-Heap priority queue with mutex protection. Implemented semaphore-based "
         "ward capacity control and condition variable waits. Implemented the memory allocator "
         "(Best-Fit, First-Fit, Worst-Fit) with coalescing. Performed Valgrind testing.", S_CELL)],
    ]

    col_widths = [38*mm, 22*mm, 20*mm, 88*mm]
    ctbl = Table(contrib_data, colWidths=col_widths, repeatRows=1)
    ctbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, 0),  C_DEEP),
        ('TEXTCOLOR',     (0, 0), (-1, 0),  C_WHITE),
        ('FONTNAME',      (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',      (0, 0), (-1, 0),  9),
        ('FONTNAME',      (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE',      (0, 1), (-1, -1), 8.5),
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('GRID',          (0, 0), (-1, -1), 0.5, C_GRAY2),
        ('ROWBACKGROUNDS',(0, 1), (-1, -1), [C_WHITE, C_GRAY1]),
        ('TOPPADDING',    (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('LEFTPADDING',   (0, 0), (-1, -1), 8),
        ('BACKGROUND',    (0, 1), (0, 1),   HexColor("#FDEDEC")),
        ('BACKGROUND',    (0, 2), (0, 2),   HexColor("#EBF5FB")),
    ]))
    story.append(ctbl)
    story.append(sp(16))

    # Final declaration
    story.append(HRFlowable(width="100%", thickness=1, color=C_GRAY2, spaceAfter=10))
    story.append(Paragraph(
        "<b>Declaration:</b> All work presented in this report is the original work of the group members listed above. "
        "All code was written, tested, and debugged collaboratively in accordance with the academic integrity "
        "policy of FAST-NUCES, CFD Campus.", S_BODY))
    story.append(sp(8))
    story.append(Paragraph("<b>End of Report.</b>", make_style('end', fontSize=10,
                           textColor=C_GRAY3, fontName='Helvetica-Oblique', alignment=TA_CENTER)))

    # ── Build ──
    doc.build(story,
              onFirstPage=on_first_page,
              onLaterPages=on_page)
    print("PDF built successfully.")

build_pdf("d:/hospital/report.pdf")