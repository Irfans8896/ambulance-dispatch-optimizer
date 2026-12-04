import os
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Inches, Pt

# =============================================================================
# THEME: MIDNIGHT EMERGENCY COMMAND (Modern Dark Slate + Cyan / Coral / Emerald)
# =============================================================================
BG_DARK = RGBColor(11, 17, 32)         # #0B1120 Deep Midnight Navy
BG_ELEVATED = RGBColor(19, 28, 49)     # #131C31 Elevated Card Surface
BG_SUBCARD = RGBColor(26, 38, 64)      # #1A2640 Inner Pill / Subcard
BORDER_SUBTLE = RGBColor(38, 53, 82)   # #263552 Crisp Dark Border
BORDER_GLOW = RGBColor(56, 189, 248)   # #38BDF8 Cyan Highlight Border

TEXT_WHITE = RGBColor(248, 250, 252)   # #F8FAFC Primary Heading
TEXT_BODY = RGBColor(226, 232, 240)    # #E2E8F0 Clean Readable Body
TEXT_MUTED = RGBColor(148, 163, 184)   # #94A3B8 Captions & Labels

CYAN = RGBColor(56, 189, 248)          # #38BDF8 Routing & System
BLUE = RGBColor(59, 130, 246)          # #3B82F6 Core Accent
CORAL = RGBColor(244, 63, 94)          # #F43F5E Emergency & Closures
EMERALD = RGBColor(16, 185, 129)       # #10B981 Success & Verified
AMBER = RGBColor(245, 158, 11)         # #F59E0B Weather & Alerts
VIOLET = RGBColor(167, 139, 250)       # #A78BFA AI & Clustering

FONT_HEAD = "Avenir Next"
FONT_BODY = "Avenir Next"


# =============================================================================
# OPENXML TRANSITIONS & SMOOTH ENTRANCE ANIMATIONS
# =============================================================================
def add_slide_transition(slide, style="fade"):
    """Transitions disabled for maximum cross-device compatibility."""
    return


def add_entrance_animations(slide, groups):
    """Animations disabled for maximum cross-device compatibility."""
    return


# =============================================================================
# UI COMPONENT HELPERS
# =============================================================================
def set_bg(slide, color=BG_DARK):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_speaker_notes(slide, text):
    # Note: python-pptx 1.0.2 notes_slide emits notesMaster XML that Apple Keynote rejects;
    # speaker talking points are kept in build_presentation.py and docs/PRESENTATION_SPEAKER_NOTES.md.
    return


def add_header(slide, title, category, slide_num, accent=CYAN):
    set_bg(slide, BG_DARK)

    # Top glowing hairline bar
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.07))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()

    # Subtle bottom footer line
    footer = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(7.16), Inches(12.033), Inches(0.015))
    footer.fill.solid()
    footer.fill.fore_color.rgb = BORDER_SUBTLE
    footer.line.fill.background()

    ft_txt = slide.shapes.add_textbox(Inches(0.65), Inches(7.2), Inches(9.5), Inches(0.24))
    ft_tf = ft_txt.text_frame
    ft_tf.margin_left = ft_tf.margin_top = ft_tf.margin_right = ft_tf.margin_bottom = 0
    fp = ft_tf.paragraphs[0]
    fp.text = "Ambulance Dispatch & Route Optimizer  •  Problem Statement #19"
    fp.font.name = FONT_BODY
    fp.font.size = Pt(9)
    fp.font.color.rgb = TEXT_MUTED

    # Category pill
    cat_box = slide.shapes.add_textbox(Inches(0.65), Inches(0.22), Inches(10.2), Inches(0.26))
    ctf = cat_box.text_frame
    ctf.margin_left = ctf.margin_top = ctf.margin_right = ctf.margin_bottom = 0
    cp = ctf.paragraphs[0]
    cp.text = category.upper()
    cp.font.name = FONT_HEAD
    cp.font.size = Pt(10)
    cp.font.bold = True
    cp.font.color.rgb = accent

    # Slide Title
    t_box = slide.shapes.add_textbox(Inches(0.65), Inches(0.46), Inches(10.8), Inches(0.5))
    ttf = t_box.text_frame
    ttf.word_wrap = True
    ttf.margin_left = ttf.margin_top = ttf.margin_right = ttf.margin_bottom = 0
    tp = ttf.paragraphs[0]
    tp.text = title
    tp.font.name = FONT_HEAD
    tp.font.size = Pt(22)
    tp.font.bold = True
    tp.font.color.rgb = TEXT_WHITE

    # Slide Number Pill
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.75), Inches(0.32), Inches(0.93), Inches(0.42))
    badge.fill.solid()
    badge.fill.fore_color.rgb = BG_ELEVATED
    badge.line.color.rgb = BORDER_SUBTLE
    badge.line.width = Pt(1)
    btf = badge.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    btf.margin_left = btf.margin_top = btf.margin_right = btf.margin_bottom = 0
    bp = btf.paragraphs[0]
    bp.text = f"{slide_num:02d} / 15"
    bp.alignment = PP_ALIGN.CENTER
    bp.font.name = FONT_HEAD
    bp.font.size = Pt(10.5)
    bp.font.bold = True
    bp.font.color.rgb = accent

    return [strip, cat_box, t_box, badge]


def add_card(slide, left, top, width, height, bg=BG_ELEVATED, border=BORDER_SUBTLE, accent_top=None, accent_left=None):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = border
    card.line.width = Pt(1.1)
    parts = [card]

    if accent_top is not None:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left + Inches(0.18), top + Inches(0.02), width - Inches(0.36), Inches(0.055))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent_top
        bar.line.fill.background()
        parts.append(bar)

    if accent_left is not None:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left + Inches(0.03), top + Inches(0.16), Inches(0.065), height - Inches(0.32))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent_left
        bar.line.fill.background()
        parts.append(bar)

    return parts


def add_card_text(slide, left, top, width, height, heading, bullets, accent=CYAN, bg=BG_ELEVATED, heading_size=14, body_size=11.5):
    parts = add_card(slide, left, top, width, height, bg=bg, accent_top=accent)

    tb = slide.shapes.add_textbox(left + Inches(0.24), top + Inches(0.18), width - Inches(0.48), height - Inches(0.3))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = FONT_HEAD
    p0.font.size = Pt(heading_size)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(8)

    for item in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        p.font.name = FONT_BODY
        p.font.size = Pt(body_size)
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = f"▸  {lead}: "
            r1.font.bold = True
            r1.font.color.rgb = TEXT_WHITE
            r2 = p.add_run()
            r2.text = rest
            r2.font.color.rgb = TEXT_BODY
        else:
            r = p.add_run()
            r.text = f"▸  {item}"
            r.font.color.rgb = TEXT_BODY

    parts.append(tb)
    return parts


def add_kpi_card(slide, left, top, width, height, big_val, title, subtitle, accent=CYAN):
    parts = add_card(slide, left, top, width, height, bg=BG_ELEVATED, accent_top=accent)
    tb = slide.shapes.add_textbox(left + Inches(0.22), top + Inches(0.18), width - Inches(0.44), height - Inches(0.28))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.text = big_val
    p1.font.name = FONT_HEAD
    p1.font.size = Pt(28)
    p1.font.bold = True
    p1.font.color.rgb = accent

    p2 = tf.add_paragraph()
    p2.text = title
    p2.font.name = FONT_HEAD
    p2.font.size = Pt(12.5)
    p2.font.bold = True
    p2.font.color.rgb = TEXT_WHITE
    p2.space_before = Pt(3)

    p3 = tf.add_paragraph()
    p3.text = subtitle
    p3.font.name = FONT_BODY
    p3.font.size = Pt(10)
    p3.font.color.rgb = TEXT_MUTED
    p3.space_before = Pt(3)

    parts.append(tb)
    return parts


def add_takeaway_banner(slide, left, top, width, height, label, message, accent=EMERALD):
    parts = add_card(slide, left, top, width, height, bg=BG_SUBCARD, border=accent, accent_left=accent)
    tb = slide.shapes.add_textbox(left + Inches(0.25), top + Inches(0.1), width - Inches(0.45), height - Inches(0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p = tf.paragraphs[0]
    r1 = p.add_run()
    r1.text = f"{label}:  "
    r1.font.name = FONT_HEAD
    r1.font.size = Pt(11.5)
    r1.font.bold = True
    r1.font.color.rgb = accent

    r2 = p.add_run()
    r2.text = message
    r2.font.name = FONT_BODY
    r2.font.size = Pt(11.5)
    r2.font.color.rgb = TEXT_WHITE

    parts.append(tb)
    return parts


def add_screenshot_frame(slide, img_path, left, top, max_w, max_h, caption="", accent=CYAN):
    parts = add_card(slide, left, top, max_w, max_h, bg=BG_ELEVATED, border=BORDER_SUBTLE, accent_top=accent)

    if os.path.exists(img_path):
        with Image.open(img_path) as im:
            iw, ih = im.size
        pad_x = Inches(0.18)
        pad_top = Inches(0.18)
        pad_bot = Inches(0.42 if caption else 0.18)
        avail_w = max_w - 2 * pad_x
        avail_h = max_h - pad_top - pad_bot
        scale = min(avail_w / iw, avail_h / ih)
        disp_w = iw * scale
        disp_h = ih * scale
        img_left = left + (max_w - disp_w) / 2
        img_top = top + pad_top + (avail_h - disp_h) / 2
        pic = slide.shapes.add_picture(img_path, img_left, img_top, width=disp_w, height=disp_h)
        parts.append(pic)

    if caption:
        cb = slide.shapes.add_textbox(left + Inches(0.18), top + max_h - Inches(0.36), max_w - Inches(0.36), Inches(0.28))
        ctf = cb.text_frame
        ctf.margin_left = ctf.margin_top = ctf.margin_right = ctf.margin_bottom = 0
        cp = ctf.paragraphs[0]
        cp.text = caption
        cp.alignment = PP_ALIGN.CENTER
        cp.font.name = FONT_BODY
        cp.font.size = Pt(9.5)
        cp.font.color.rgb = TEXT_MUTED
        parts.append(cb)

    return parts


def add_flow_box(slide, left, top, width, height, title, subtitle="", accent=CYAN, bg=BG_SUBCARD):
    """Add a rounded flowchart process node."""
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    box.adjustments[0] = 0.08
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = accent
    box.line.width = Pt(1.5)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.06)
    tf.margin_bottom = Inches(0.06)

    p1 = tf.paragraphs[0]
    p1.text = title
    p1.alignment = PP_ALIGN.CENTER
    p1.font.name = FONT_HEAD
    p1.font.size = Pt(11)
    p1.font.bold = True
    p1.font.color.rgb = TEXT_WHITE

    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.alignment = PP_ALIGN.CENTER
        p2.font.name = FONT_BODY
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_BODY
        p2.space_before = Pt(2)
    return box


def add_flow_diamond(slide, left, top, width, height, label, accent=AMBER):
    """Add a diamond flowchart decision node."""
    dia = slide.shapes.add_shape(MSO_SHAPE.DIAMOND, left, top, width, height)
    dia.fill.solid()
    dia.fill.fore_color.rgb = BG_ELEVATED
    dia.line.color.rgb = accent
    dia.line.width = Pt(1.6)
    tf = dia.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.18)
    tf.margin_right = Inches(0.18)
    p = tf.paragraphs[0]
    p.text = label
    p.alignment = PP_ALIGN.CENTER
    p.font.name = FONT_HEAD
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = accent
    return dia


def add_flow_arrow(slide, left, top, width, height, direction="right", label="", color=CYAN):
    """Add a directional flowchart arrow with an optional YES/NO label."""
    shape_type = MSO_SHAPE.RIGHT_ARROW if direction == "right" else MSO_SHAPE.DOWN_ARROW
    arr = slide.shapes.add_shape(shape_type, left, top, width, height)
    arr.fill.solid()
    arr.fill.fore_color.rgb = color
    arr.line.fill.background()

    if label:
        lx = left - Inches(0.12) if direction == "down" else left
        ly = top + (height - Inches(0.24)) / 2 if direction == "down" else top - Inches(0.24)
        lw = width + Inches(0.24) if direction == "down" else width
        tb = slide.shapes.add_textbox(lx, ly, lw, Inches(0.22))
        tf = tb.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = label
        p.alignment = PP_ALIGN.CENTER
        p.font.name = FONT_HEAD
        p.font.size = Pt(8.5)
        p.font.bold = True
        p.font.color.rgb = color
    return arr


# =============================================================================
# MAIN PRESENTATION GENERATOR (15 SIMPLE, PRESENTABLE, ANIMATED SLIDES)
# =============================================================================
def generate_powerpoint():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, BG_DARK)

    top_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.1))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = CORAL
    top_bar.line.fill.background()

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(0.9), Inches(4.6), Inches(0.42))
    badge.fill.solid()
    badge.fill.fore_color.rgb = BG_ELEVATED
    badge.line.color.rgb = CORAL
    badge.line.width = Pt(1.2)
    btf = badge.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.text = "PROBLEM STATEMENT #19  •  LIVE SYSTEM DEMO"
    bp.alignment = PP_ALIGN.CENTER
    bp.font.name = FONT_HEAD
    bp.font.size = Pt(10.5)
    bp.font.bold = True
    bp.font.color.rgb = CORAL

    title_box = s1.shapes.add_textbox(Inches(0.9), Inches(1.55), Inches(11.5), Inches(1.55))
    ttf = title_box.text_frame
    ttf.word_wrap = True
    ttf.margin_left = ttf.margin_top = 0
    tp1 = ttf.paragraphs[0]
    tp1.text = "Ambulance Dispatch & Route Optimizer"
    tp1.font.name = FONT_HEAD
    tp1.font.size = Pt(40)
    tp1.font.bold = True
    tp1.font.color.rgb = TEXT_WHITE

    tp2 = ttf.add_paragraph()
    tp2.text = "Getting the right ambulance to the right patient and hospital — faster, even in traffic & floods."
    tp2.font.name = FONT_BODY
    tp2.font.size = Pt(17)
    tp2.font.color.rgb = TEXT_MUTED
    tp2.space_before = Pt(8)

    # 4 Simple Value Pills
    pillars = [
        ("0.15 ms", "Instant Routing", CYAN),
        ("6.5% Faster", "499 Traffic Trials", EMERALD),
        ("47.4% Closer", "Smart Standby", VIOLET),
        ("92 / 92", "Tests Passing", AMBER),
    ]
    pillar_groups = []
    for idx, (val, lbl, col) in enumerate(pillars):
        x = Inches(0.9 + idx * 2.95)
        pillar_groups.append(add_kpi_card(s1, x, Inches(3.35), Inches(2.7), Inches(1.35), val, lbl, "", accent=col))

    # Team Cards
    c1 = add_card_text(
        s1, Inches(0.9), Inches(5.05), Inches(5.6), Inches(1.45),
        "CANDIDATE 1  •  SYSTEM & ALGORITHMS",
        [("Irfan", "Registration No. 25091A3298")],
        accent=CYAN, heading_size=10.5, body_size=14
    )
    c2 = add_card_text(
        s1, Inches(6.83), Inches(5.05), Inches(5.6), Inches(1.45),
        "CANDIDATE 2  •  FULL-STACK & TELEMETRY",
        [("Co-Author", "Registration No. 25091A3297")],
        accent=EMERALD, heading_size=10.5, body_size=14
    )

    add_speaker_notes(s1, """
Welcome everyone. Today we are presenting our project: the Ambulance Dispatch and Route Optimizer, built for Problem Statement 19.
In simple words, our system helps emergency operators send the fastest available ambulance to a patient and route it to the best hospital with an open ICU bed — even when roads are flooded, jammed, or closed.
""")

    # =========================================================================
    # SLIDE 2: WHAT PROBLEM ARE WE SOLVING? (PLAIN-ENGLISH FLOWCHART)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    hdr2 = add_header(s2, "How Our System Saves Time: End-to-End Rescue Flow", "The Big Picture", 2, accent=CORAL)

    p_card = add_card_text(
        s2, Inches(0.65), Inches(1.25), Inches(5.85), Inches(1.95),
        "OLD WAY (SLOW & RISKY)",
        [
            ("Straight-Line Guess", "Ignores traffic jams, floods, or closed streets."),
            ("Blind Hospital Drop", "Hospital might be full or lack a Cardiac ICU."),
        ],
        accent=CORAL, heading_size=12.5, body_size=11.5
    )

    s_card = add_card_text(
        s2, Inches(6.83), Inches(1.25), Inches(5.85), Inches(1.95),
        "OUR SMART WAY (FAST & SAFE)",
        [
            ("Real Road Time", "Checks live traffic, rain/floods, and road closures."),
            ("Right Hospital Bed", "Confirms open specialist ICU bed before driving."),
        ],
        accent=EMERALD, heading_size=12.5, body_size=11.5
    )

    # Visual End-to-End Flowchart
    add_flow_box(s2, Inches(0.65), Inches(3.7), Inches(2.05), Inches(1.3), "1. Call Comes In", "Pin street + Urgency 1–5", accent=CORAL)
    add_flow_arrow(s2, Inches(2.78), Inches(4.2), Inches(0.45), Inches(0.28), "right", color=CYAN)
    add_flow_diamond(s2, Inches(3.32), Inches(3.55), Inches(1.95), Inches(1.6), "Any Free\nAmbulance?", accent=AMBER)

    add_flow_arrow(s2, Inches(5.35), Inches(4.2), Inches(0.55), Inches(0.28), "right", label="YES", color=EMERALD)
    add_flow_box(s2, Inches(5.98), Inches(3.7), Inches(2.05), Inches(1.3), "2. Pick Fastest", "Lowest real road ETA", accent=CYAN)
    add_flow_arrow(s2, Inches(8.11), Inches(4.2), Inches(0.45), Inches(0.28), "right", color=CYAN)
    add_flow_box(s2, Inches(8.64), Inches(3.7), Inches(1.85), Inches(1.3), "3. Best Route", "Skip blocked roads", accent=BLUE)
    add_flow_arrow(s2, Inches(10.57), Inches(4.2), Inches(0.45), Inches(0.28), "right", color=EMERALD)
    add_flow_box(s2, Inches(11.1), Inches(3.7), Inches(1.58), Inches(1.3), "4. Right ICU", "Open bed ready", accent=EMERALD)

    # NO branch below diamond
    add_flow_arrow(s2, Inches(4.15), Inches(5.2), Inches(0.28), Inches(0.38), "down", label="NO", color=CORAL)
    add_flow_box(s2, Inches(3.05), Inches(5.62), Inches(2.5), Inches(0.55), "Priority Waiting Queue", "Level 5 goes first", accent=CORAL, bg=BG_ELEVATED)

    banner2 = add_takeaway_banner(
        s2, Inches(0.65), Inches(6.32), Inches(12.03), Inches(0.65),
        "EASY WAY TO EXPLAIN",
        "Think of it as Emergency Google Maps + Hospital Bed Checker + Smart Fleet Planner in one screen.",
        accent=CYAN
    )

    add_speaker_notes(s2, """
To explain why we built this: in normal manual dispatch, operators often pick whichever ambulance looks closest on a map, without knowing about road closures, rain, or whether the nearest hospital actually has an ICU bed free.
Our system solves this in four simple steps: take the call, pick the fastest ambulance by real road time, avoid blocked or flooded roads, and guide the crew straight to a hospital that can treat the patient.
""")

    # =========================================================================
    # SLIDE 3: ALL 8 PROJECT OBJECTIVES AT A GLANCE
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    hdr3 = add_header(s3, "All 8 Core Project Objectives in Plain English", "Executive Scope", 3, accent=CYAN)

    objs = [
        ("1. Call Intake & Queue", "Pin any street, score urgency 1–5, and queue calls if fleet is full.", CORAL),
        ("2. Nearest Ambulance", "Compare real road travel time across every available unit.", CYAN),
        ("3. Fastest Road Route", "Run Dijkstra's algorithm in 0.15 ms to find the quickest path.", BLUE),
        ("4. Traffic, Weather & Closures", "Adjust road speeds for rain, flood, rush hour, or closed roads.", AMBER),
        ("5. Right Hospital & Driver HUD", "Match open ICU beds by specialty & let drivers escalate mid-trip.", EMERALD),
        ("6. Accident Hotspots (AI)", "Group past emergencies using DBSCAN & K-Means clustering.", VIOLET),
        ("7. Smart Standby (Hungarian)", "Park idle ambulances near hotspots (47.4% closer response).", VIOLET),
        ("8. Clean Modular Design", "Clean OOP classes + 92 automated tests passing 100%.", EMERALD),
    ]
    obj_cards = []
    for i, (ttl, desc, col) in enumerate(objs):
        col_i = i % 2
        row_i = i // 2
        x = Inches(0.65 + col_i * 6.18)
        y = Inches(1.28 + row_i * 1.42)
        obj_cards.append(add_card_text(
            s3, x, y, Inches(5.85), Inches(1.25),
            ttl, [desc], accent=col, heading_size=13, body_size=11
        ))

    add_speaker_notes(s3, """
Our project covers eight main goals. On the left, goals 1 through 4 handle the emergency call, choose the nearest ambulance, calculate the fastest route with Dijkstra's algorithm, and react to traffic, rain, and road closures.
On the right, goals 5 through 8 match the right hospital, predict accident hotspots with machine learning, pre-position idle ambulances using the Hungarian algorithm, and keep the entire codebase cleanly tested with 92 automated tests.
""")

    # =========================================================================
    # SLIDE 4: HOW THE SYSTEM WORKS (ARCHITECTURE)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    hdr4 = add_header(s4, "How Everything Connects: 3 Simple Layers", "System Architecture", 4, accent=BLUE)

    l1 = add_card_text(
        s4, Inches(0.65), Inches(1.3), Inches(5.35), Inches(1.7),
        "1. FRONTEND (WHAT USERS SEE)",
        [
            ("Dispatcher Map", "Interactive Leaflet GIS map of Nandyal's 6 junctions & 9 roads."),
            ("Driver Cockpit", "Simple mobile-friendly screen for ambulance crews."),
        ],
        accent=CYAN, heading_size=12, body_size=11
    )
    l2 = add_card_text(
        s4, Inches(0.65), Inches(3.15), Inches(5.35), Inches(1.85),
        "2. SMART ENGINE (PYTHON + FLASK)",
        [
            ("Routing Brain", "Custom Dijkstra shortest-path + live detour rerouting."),
            ("AI & Matching", "DBSCAN/K-Means hotspots + Hungarian fleet placement."),
        ],
        accent=VIOLET, heading_size=12, body_size=11
    )
    l3 = add_card_text(
        s4, Inches(0.65), Inches(5.15), Inches(5.35), Inches(1.75),
        "3. LIVE DATA (SQLITE DATABASE)",
        [
            ("Live State", "Tracks ambulances, hospital ICU beds, and road status."),
            ("Audit Logs", "Saves every dispatch & exports reports to CSV."),
        ],
        accent=EMERALD, heading_size=12, body_size=11
    )

    arch_img = add_screenshot_frame(
        s4, "reports/system_architecture.png",
        Inches(6.25), Inches(1.3), Inches(6.43), Inches(5.6),
        caption="End-to-End Architecture: Browser UI -> Flask APIs -> Graph & ML Engine -> SQLite",
        accent=BLUE
    )

    add_speaker_notes(s4, """
Think of the software in three simple layers.
First is what users see: the live city map for dispatchers and a dedicated screen for ambulance drivers.
Second is the Python brain that runs Dijkstra's routing, weather checks, and AI clustering.
Third is the SQLite database that keeps ambulance locations, hospital beds, and road conditions synced in real time.
""")

    # =========================================================================
    # SLIDE 5: OBJECTIVE 1 — CALL INTAKE & WAITING QUEUE FLOWCHART
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    hdr5 = add_header(s5, "Objective 1: Call Intake & Priority Queue Flowchart", "Goal 1  •  Incident Intake", 5, accent=CORAL)

    # Vertical Decision Flowchart on the left
    add_flow_box(s5, Inches(0.65), Inches(1.3), Inches(5.35), Inches(0.95), "1. Emergency Call Entered", "Click map or pick preset • Set Severity (1–5) & Injury Type", accent=CORAL)
    add_flow_arrow(s5, Inches(3.18), Inches(2.3), Inches(0.28), Inches(0.35), "down", color=CYAN)
    add_flow_diamond(s5, Inches(1.95), Inches(2.7), Inches(2.75), Inches(1.25), "Is an Ambulance\nAvailable?", accent=AMBER)

    # YES branch (left)
    add_flow_arrow(s5, Inches(1.95), Inches(4.02), Inches(0.28), Inches(0.38), "down", label="YES", color=EMERALD)
    add_flow_box(s5, Inches(0.65), Inches(4.48), Inches(2.55), Inches(1.15), "Dispatch Now", "Send fastest unit + route", accent=EMERALD)

    # NO branch (right)
    add_flow_arrow(s5, Inches(4.35), Inches(4.02), Inches(0.28), Inches(0.38), "down", label="NO", color=CORAL)
    add_flow_box(s5, Inches(3.45), Inches(4.48), Inches(2.55), Inches(1.15), "Priority Queue", "Level 5 jumps ahead of Level 2", accent=CORAL)

    add_takeaway_banner(
        s5, Inches(0.65), Inches(5.9), Inches(5.35), Inches(1.0),
        "AUTO-DISPATCH",
        "As soon as a unit finishes or Admin Surge adds a reserve unit, the top queued patient launches automatically.",
        accent=AMBER
    )

    triage_img = add_screenshot_frame(
        s5, "reports/dispatches_triage.png",
        Inches(6.35), Inches(1.3), Inches(6.33), Inches(5.6),
        caption="Live Dispatch Table: Active Trips, Severity Badges & Waiting Queue",
        accent=CORAL
    )

    add_speaker_notes(s5, """
Goal 1 is getting an emergency into the system in seconds. The dispatcher simply clicks on the map or chooses a neighborhood preset, picks the injury type, and sets severity from 1 to 5.
And if all ambulances are busy during a big accident, the call goes into a priority waiting queue—so critical Level 5 patients are always served first as soon as an ambulance frees up.
""")

    # =========================================================================
    # SLIDE 6: OBJECTIVE 2 — PICKING THE NEAREST AVAILABLE AMBULANCE
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    hdr6 = add_header(s6, "Objective 2: Picking the Fastest Available Ambulance", "Goal 2  •  Fleet Selection", 6, accent=CYAN)

    k1 = add_kpi_card(s6, Inches(0.65), Inches(1.3), Inches(3.8), Inches(1.65), "ONLY IDLE", "Free Units Considered", "Busy or off-duty units are skipped safely", accent=EMERALD)
    k2 = add_kpi_card(s6, Inches(4.75), Inches(1.3), Inches(3.8), Inches(1.65), "ROAD TIME", "Not Straight-Line Distance", "Checks actual streets, traffic & closures", accent=CYAN)
    k3 = add_kpi_card(s6, Inches(8.85), Inches(1.3), Inches(3.83), Inches(1.65), "0.15 ms", "Decision Speed", "Evaluates all ambulances + hospitals instantly", accent=VIOLET)

    comp_left = add_card_text(
        s6, Inches(0.65), Inches(3.22), Inches(5.85), Inches(2.7),
        "WHY STRAIGHT-LINE DISTANCE FAILS",
        [
            ("River or Closed Road", "Ambulance A is 1 km away as the crow flies, but its bridge is closed."),
            ("Traffic Jam", "Ambulance B is 2.5 km away on an open highway and arrives twice as fast."),
            ("Our Rule", "We run Dijkstra for every idle unit and pick the lowest real ETA."),
        ],
        accent=CORAL, heading_size=12.5, body_size=11.5
    )

    comp_right = add_card_text(
        s6, Inches(6.83), Inches(3.22), Inches(5.85), Inches(2.7),
        "PROVEN IN 499 SIMULATED TRIALS",
        [
            ("Changed the Winner", "In 19 out of 499 traffic tests, our smart picker beat naive distance."),
            ("Combined Trip Scoring", "Checks: Ambulance -> Patient + Patient -> Right Hospital."),
            ("Zero Double-Booking", "Database locks ensure two calls never grab the same ambulance."),
        ],
        accent=EMERALD, heading_size=12.5, body_size=11.5
    )

    b6 = add_takeaway_banner(
        s6, Inches(0.65), Inches(6.15), Inches(12.03), Inches(0.75),
        "KEY IDEA",
        "Closest on the map isn't always fastest on the road. Our system always picks the ambulance that reaches the patient soonest.",
        accent=CYAN
    )

    add_speaker_notes(s6, """
Goal 2 is choosing the best ambulance. Instead of measuring a straight line on the map, we check real driving time on open roads.
If a nearby ambulance is blocked by a closed road or heavy jam, our system automatically picks a slightly farther unit that can get there faster. Across 499 test scenarios, smart selection changed the winning ambulance 19 times.
""")

    # =========================================================================
    # SLIDE 7: OBJECTIVE 3 — DIJKSTRA ROUTE FLOWCHART
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    hdr7 = add_header(s7, "Objective 3: How Dijkstra Picks the Fastest Route (0.15 ms)", "Goal 3  •  Shortest Path Flowchart", 7, accent=BLUE)

    # 4-Step Vertical Flowchart on the left
    add_flow_box(s7, Inches(0.65), Inches(1.3), Inches(5.45), Inches(0.95), "1. Start at Ambulance Junction", "City map = 6 junctions & 9 two-way roads", accent=BLUE)
    add_flow_arrow(s7, Inches(3.23), Inches(2.3), Inches(0.28), Inches(0.32), "down", color=CYAN)
    add_flow_box(s7, Inches(0.65), Inches(2.67), Inches(5.45), Inches(0.95), "2. Measure Each Road's Real Cost", "Road Time = Base Time × Traffic × Weather", accent=CYAN)
    add_flow_arrow(s7, Inches(3.23), Inches(3.67), Inches(0.28), Inches(0.32), "down", color=AMBER)
    add_flow_box(s7, Inches(0.65), Inches(4.04), Inches(5.45), Inches(0.95), "3. Skip Any Closed Streets", "Closed roads are blocked out automatically", accent=CORAL)
    add_flow_arrow(s7, Inches(3.23), Inches(5.04), Inches(0.28), Inches(0.32), "down", color=EMERALD)
    add_flow_box(s7, Inches(0.65), Inches(5.41), Inches(5.45), Inches(1.48), "4. Pick Fastest 2-Leg Path + Export", "Leg 1: Unit -> Patient  |  Leg 2: Patient -> Hospital\nShows hop-by-hop Route Inspector & CSV export", accent=EMERALD, bg=BG_ELEVATED)

    map_img = add_screenshot_frame(
        s7, "reports/gis_dispatch_map.png",
        Inches(6.35), Inches(1.3), Inches(6.33), Inches(5.6),
        caption="Live Leaflet GIS Map: Animated Ambulance Path & Route Inspector",
        accent=BLUE
    )

    add_speaker_notes(s7, """
Goal 3 is finding the quickest road path. We model Nandyal's road network as junctions and connecting streets, where each street has a travel-time weight.
Our custom Dijkstra algorithm checks the fastest road hops in just 0.15 milliseconds and draws both legs of the trip—ambulance to patient, and patient to hospital—right on the live map.
""")

    # =========================================================================
    # SLIDE 8: OBJECTIVE 4A — LIVE TRAFFIC & ROAD CLOSURES FLOWCHART
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    hdr8 = add_header(s8, "Objective 4A: Live Traffic & Mid-Trip Rerouting Flowchart", "Goal 4  •  Dynamic Road Conditions", 8, accent=AMBER)

    t1 = add_card_text(
        s8, Inches(0.65), Inches(1.28), Inches(5.85), Inches(1.85),
        "TRAFFIC MULTIPLIERS (REAL SPEED)",
        [
            ("Low (1.0x)", "Normal open road speed."),
            ("Medium (1.5x)  /  Heavy (2.5x)", "Slows road down so routes avoid jams."),
        ],
        accent=AMBER, heading_size=12, body_size=11.5
    )

    t2 = add_card_text(
        s8, Inches(6.83), Inches(1.28), Inches(5.85), Inches(1.85),
        "ROAD CLOSURES (1 CLICK)",
        [
            ("Mark Road Closed", "Removes that street from the map graph instantly."),
            ("Zero Dead-Ends", "Ambulances never get sent onto a blocked road."),
        ],
        accent=CORAL, heading_size=12, body_size=11.5
    )

    # Mid-Trip Rerouting Flowchart
    add_flow_box(s8, Inches(0.65), Inches(3.65), Inches(2.2), Inches(1.25), "Ambulance Moving", "Driving on planned route", accent=CYAN)
    add_flow_arrow(s8, Inches(2.93), Inches(4.12), Inches(0.45), Inches(0.28), "right", color=CYAN)
    add_flow_diamond(s8, Inches(3.46), Inches(3.48), Inches(2.05), Inches(1.58), "Road Ahead\nClosed?", accent=AMBER)

    # NO branch (down)
    add_flow_arrow(s8, Inches(4.35), Inches(5.1), Inches(0.28), Inches(0.35), "down", label="NO", color=EMERALD)
    add_flow_box(s8, Inches(3.25), Inches(5.5), Inches(2.5), Inches(0.55), "Keep Driving Normally", "No detour needed", accent=EMERALD, bg=BG_ELEVATED)

    # YES branch (right)
    add_flow_arrow(s8, Inches(5.58), Inches(4.12), Inches(0.55), Inches(0.28), "right", label="YES", color=CORAL)
    add_flow_box(s8, Inches(6.21), Inches(3.65), Inches(2.0), Inches(1.25), "Lock Junction", "Anchor at current node", accent=AMBER)
    add_flow_arrow(s8, Inches(8.29), Inches(4.12), Inches(0.42), Inches(0.28), "right", color=CORAL)
    add_flow_box(s8, Inches(8.79), Inches(3.65), Inches(1.75), Inches(1.25), "Drop Road", "Delete blocked edge", accent=CORAL)
    add_flow_arrow(s8, Inches(10.62), Inches(4.12), Inches(0.42), Inches(0.28), "right", color=EMERALD)
    add_flow_box(s8, Inches(11.12), Inches(3.65), Inches(1.56), Inches(1.25), "New Detour", "Reroutes live!", accent=EMERALD)

    b8 = add_takeaway_banner(
        s8, Inches(0.65), Inches(6.22), Inches(12.03), Inches(0.72),
        "PROVEN IN 499 TRIALS",
        "Live rerouting changed the path 25 times and cut average travel time by 6.5% (3.1 min -> 2.9 min).",
        accent=EMERALD
    )

    add_speaker_notes(s8, """
Goal 4 makes our routing react to the real world. Operators can toggle traffic between Low, Medium, and Heavy, or close a road completely due to an accident or construction.
Even better, if a road closes while an ambulance is already driving, our live rerouting engine anchors the ambulance at its next junction and draws a clean detour automatically.
""")

    # =========================================================================
    # SLIDE 9: OBJECTIVE 4B — WEATHER & RUSH-HOUR MULTIPLIERS
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    hdr9 = add_header(s9, "Objective 4B: Weather & Rush-Hour Speed Adjustments", "Goal 4  •  Weather & Peak Traffic", 9, accent=AMBER)

    # 4 Visual Weather Cards
    weathers = [
        ("CLEAR SKY", "1.0x", "Normal road speed. Baseline ETAs apply.", EMERALD),
        ("HEAVY RAIN", "1.4x", "Wet roads add +40% travel time.", CYAN),
        ("MONSOON / FLOOD", "2.2x", "Waterlogging more than doubles travel time!", CORAL),
        ("RUSH HOUR", "1.3x", "Peak traffic stacks on top of weather.", AMBER),
    ]
    w_cards = []
    for i, (w_name, mult, w_desc, col) in enumerate(weathers):
        x = Inches(0.65 + i * 3.1)
        w_cards.append(add_kpi_card(s9, x, Inches(1.3), Inches(2.85), Inches(2.2), mult, w_name, w_desc, accent=col))

    w_left = add_card_text(
        s9, Inches(0.65), Inches(3.78), Inches(5.85), Inches(2.15),
        "AUTOMATIC FLOOD & ETA WARNINGS",
        [
            ("Instant Graph Update", "Switching to Flood updates every street weight in 1 click."),
            ("Color-Coded Alerts", "Dashboard flashes flood ETA warnings so crews know delays."),
            ("Re-Evaluate All Trips", "Active dispatches recalculate their arrival times immediately."),
        ],
        accent=CORAL, heading_size=12.5, body_size=11.5
    )

    w_right = add_card_text(
        s9, Inches(6.83), Inches(3.78), Inches(5.85), Inches(2.15),
        "SIMPLE MATH BEHIND THE SCENES",
        [
            ("Base Road Time", "Say a road normally takes 2.0 minutes."),
            ("Flood + Rush Hour", "2.0 min × 2.2 (Flood) × 1.3 (Rush Hour) = 5.72 minutes."),
            ("Why It Helps", "Prevents giving false hope; picks drier/faster alternate roads."),
        ],
        accent=AMBER, heading_size=12.5, body_size=11.5
    )

    b9 = add_takeaway_banner(
        s9, Inches(0.65), Inches(6.18), Inches(12.03), Inches(0.74),
        "IN SIMPLE WORDS",
        "Just like real driving slows down during a monsoon storm or 6 PM rush hour, our map scales road times automatically.",
        accent=AMBER
    )

    add_speaker_notes(s9, """
Road closures aren't the only delay—weather and rush hour matter too.
Our system includes one-click weather modes: Clear, Rain at 1.4x, Monsoon Flood at 2.2x, plus a Rush Hour toggle at 1.3x.
When flood conditions are turned on, every road weight updates instantly, flood warnings appear, and active trips recalculate realistic arrival times.
""")

    # =========================================================================
    # SLIDE 10: OBJECTIVE 5A — HOSPITAL MATCHING FLOWCHART
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    hdr10 = add_header(s10, "Objective 5A: How We Pick the Right Hospital (Flowchart)", "Goal 5  •  Hospital Matching", 10, accent=EMERALD)

    # Top Visual Hospital Decision Flowchart
    add_flow_box(s10, Inches(0.65), Inches(1.45), Inches(2.25), Inches(1.25), "1. Patient Info", "Injury type + Severity 1–5", accent=CORAL)
    add_flow_arrow(s10, Inches(2.98), Inches(1.93), Inches(0.45), Inches(0.28), "right", color=CYAN)
    add_flow_box(s10, Inches(3.51), Inches(1.45), Inches(2.35), Inches(1.25), "2. Match Specialty", "Cardiac / Trauma / Burn / Ped.", accent=CYAN)
    add_flow_arrow(s10, Inches(5.94), Inches(1.93), Inches(0.45), Inches(0.28), "right", color=CYAN)
    add_flow_diamond(s10, Inches(6.47), Inches(1.28), Inches(2.1), Inches(1.6), "Free ICU\nBed Open?", accent=AMBER)

    # YES branch (right)
    add_flow_arrow(s10, Inches(8.65), Inches(1.93), Inches(0.55), Inches(0.28), "right", label="YES", color=EMERALD)
    add_flow_box(s10, Inches(9.28), Inches(1.45), Inches(3.4), Inches(1.25), "3. Pick Shortest Drive", "Fastest route to capable ICU", accent=EMERALD)

    # NO branch (down)
    add_flow_arrow(s10, Inches(7.38), Inches(2.94), Inches(0.28), Inches(0.38), "down", label="NO (ALL FULL)", color=CORAL)
    add_flow_box(s10, Inches(5.95), Inches(3.38), Inches(3.15), Inches(0.65), "Admin Surge Mode", "Expands ICU beds + reserve unit", accent=CORAL, bg=BG_ELEVATED)

    # 4-Tier Summary Card below
    h_right = add_card_text(
        s10, Inches(0.65), Inches(4.25), Inches(12.03), Inches(1.78),
        "4-TIER HOSPITAL NETWORK (WHY WE DON'T OVERLOAD TOP HOSPITALS)",
        [
            ("Tier 1 — Apex Multi-Specialty", "Reserved for Severity 4–5 Cardiac & Critical ICU cases."),
            ("Tier 2 — Regional Trauma & Burn  |  Tier 3 — Pediatric", "Handles specialized injuries & child emergencies."),
            ("Tier 4 — Community Clinic", "Treats minor Severity 1–2 cases so Apex ICUs stay free for critical patients."),
        ],
        accent=CYAN, heading_size=12, body_size=11
    )

    b10 = add_takeaway_banner(
        s10, Inches(0.65), Inches(6.22), Inches(12.03), Inches(0.72),
        "EASY EXPLANATION",
        "We never send a heart-attack patient to a small clinic with no Cardiac ICU—the right hospital is picked on the first trip.",
        accent=EMERALD
    )

    add_speaker_notes(s10, """
Goal 5 ensures we don't just dump a patient at the closest building—we match them to the right hospital.
Before routing, the system checks three things: does the hospital have the right specialty like Cardiac or Trauma, does it have an open ICU bed, and how fast can we drive there.
And if all beds fill up during a disaster, Admin Surge expands ICU beds and activates a reserve ambulance.
""")

    # =========================================================================
    # SLIDE 11: OBJECTIVE 5B — DRIVER VIEW & MID-TRIP ESCALATION
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    hdr11 = add_header(s11, "Objective 5B: Live Driver Cockpit & Mid-Trip Updates", "Goal 5  •  Paramedic Workflow", 11, accent=EMERALD)

    drv1 = add_card_text(
        s11, Inches(0.65), Inches(1.3), Inches(7.2), Inches(2.5),
        "DEDICATED PARAMEDIC DRIVER SCREEN",
        [
            ("Clean Mobile-First View", "Drivers see only their assigned patient, route, and hospital—zero clutter."),
            ("Strict Role Security (RBAC)", "Drivers can't alter city traffic or other units; Admins manage the fleet."),
            ("One-Tap Delivery", "Tapping 'Complete Delivery' frees the ambulance & checks the waiting queue."),
        ],
        accent=EMERALD, heading_size=12.5, body_size=11.5
    )

    drv2 = add_card_text(
        s11, Inches(0.65), Inches(4.02), Inches(7.2), Inches(2.88),
        "WHAT IF THE PATIENT GETS WORSE IN THE AMBULANCE?",
        [
            ("Escalate Severity Live", "Paramedic upgrades severity (e.g., Level 3 -> Level 5 Fatal) in 1 tap."),
            ("Switch Hospital Mid-Ride", "If a closer clinic can't handle Level 5, driver switches to an Apex ICU."),
            ("Automatic Reroute", "Map immediately recalculates the fastest path to the new hospital."),
        ],
        accent=CORAL, heading_size=12.5, body_size=11.5
    )

    drv_img = add_screenshot_frame(
        s11, "reports/driver_hud.png",
        Inches(8.1), Inches(1.3), Inches(4.58), Inches(5.6),
        caption="Live Driver Cockpit: Severity Controls & Hospital Switch",
        accent=EMERALD
    )

    add_speaker_notes(s11, """
On the ambulance side, paramedics get their own clean Driver Cockpit.
If a patient's condition suddenly worsens during the ride, the crew can tap to escalate severity to Level 5 and switch to a higher-tier ICU hospital mid-trip—and the route updates automatically.
Once they arrive and tap Complete Delivery, the ambulance becomes free again.
""")

    # =========================================================================
    # SLIDE 12: OBJECTIVE 6 — ACCIDENT HOTSPOT CLUSTERING (AI / ML)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    hdr12 = add_header(s12, "Objective 6: Finding Accident Hotspots with Machine Learning", "Goal 6  •  Demand Clustering", 12, accent=VIOLET)

    c_left = add_card_text(
        s12, Inches(0.65), Inches(1.3), Inches(5.45), Inches(2.65),
        "WHY ANALYZE PAST CALLS?",
        [
            ("Spot Patterns", "Accidents aren't random—busy intersections repeat."),
            ("DBSCAN Mode", "Finds natural high-density danger zones & ignores isolated outliers."),
            ("K-Means Mode", "Splits the city into 4 clear zones for standby coverage."),
        ],
        accent=VIOLET, heading_size=12.5, body_size=11.5
    )

    c_bot = add_card_text(
        s12, Inches(0.65), Inches(4.15), Inches(5.45), Inches(2.75),
        "BUILT-IN VISUAL ANALYTICS",
        [
            ("Model Comparison", "Compare DBSCAN vs. K-Means side-by-side inside the app."),
            ("Chart.js Graphs", "Shows peak emergency hours & severity breakdown clearly."),
            ("Folium Heatmap", "Interactive color heatmap highlights high-risk streets."),
        ],
        accent=CYAN, heading_size=12.5, body_size=11.5
    )

    ana_img = add_screenshot_frame(
        s12, "reports/demand_analytics.png",
        Inches(6.35), Inches(1.3), Inches(6.33), Inches(5.6),
        caption="Demand Intelligence: Hotspot Clusters & Peak-Hour Analytics",
        accent=VIOLET
    )

    add_speaker_notes(s12, """
Goal 6 uses machine learning to study past emergency calls and find where accidents happen most often.
We support two clustering methods: DBSCAN to detect dense danger zones while ignoring random one-off calls, and K-Means to divide the city into four clean coverage zones.
Dispatchers can view these clusters directly on the map alongside Chart.js graphs and heatmaps.
""")

    # =========================================================================
    # SLIDE 13: OBJECTIVE 7 — STANDBY PRE-POSITIONING FLOWCHART
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    hdr13 = add_header(s13, "Objective 7: Smart Standby Placement Flowchart (Hungarian)", "Goal 7  •  Hungarian Pre-Positioning", 13, accent=VIOLET)

    k13_1 = add_kpi_card(s13, Inches(0.65), Inches(1.25), Inches(3.8), Inches(1.55), "47.4%", "Shorter Standby Distance", "Units wait much closer to hotspots", accent=EMERALD)
    k13_2 = add_kpi_card(s13, Inches(4.75), Inches(1.25), Inches(3.8), Inches(1.55), "1-TO-1", "Optimal Pairing", "Each free unit gets its best hotspot", accent=VIOLET)
    k13_3 = add_kpi_card(s13, Inches(8.85), Inches(1.25), Inches(3.83), Inches(1.55), "10.6 ms", "Instant Fleet Plan", "Updates standby moves in real time", accent=CYAN)

    # Visual 4-Step Standby Flowchart
    add_flow_box(s13, Inches(0.65), Inches(3.15), Inches(2.6), Inches(1.35), "1. Past Call History", "Collect past emergency coordinates", accent=CYAN)
    add_flow_arrow(s13, Inches(3.33), Inches(3.68), Inches(0.45), Inches(0.28), "right", color=VIOLET)
    add_flow_box(s13, Inches(3.86), Inches(3.15), Inches(2.6), Inches(1.35), "2. Find Hotspots", "DBSCAN / K-Means marks danger zones", accent=VIOLET)
    add_flow_arrow(s13, Inches(6.54), Inches(3.68), Inches(0.45), Inches(0.28), "right", color=VIOLET)
    add_flow_box(s13, Inches(7.07), Inches(3.15), Inches(2.6), Inches(1.35), "3. Hungarian Match", "Lowest total distance 1-to-1 pairing", accent=AMBER)
    add_flow_arrow(s13, Inches(9.75), Inches(3.68), Inches(0.45), Inches(0.28), "right", color=EMERALD)
    add_flow_box(s13, Inches(10.28), Inches(3.15), Inches(2.4), Inches(1.35), "4. Park Nearby", "Idle units wait near hotspots!", accent=EMERALD)

    p_compare = add_card_text(
        s13, Inches(0.65), Inches(4.78), Inches(12.03), Inches(1.22),
        "WHY THIS BEATS PARKING AT ONE BASE",
        [
            ("Before (Random / Single Depot)", "All idle units sit in one place—far areas wait much longer."),
            ("After (Hungarian Pre-Positioning)", "Idle units spread out smartly before calls even happen—just like ride-share apps."),
        ],
        accent=CYAN, bg=BG_SUBCARD, heading_size=11.5, body_size=11
    )

    b13 = add_takeaway_banner(
        s13, Inches(0.65), Inches(6.22), Inches(12.03), Inches(0.72),
        "SIMPLE ANALOGY",
        "Just like Uber/Ola sends drivers near busy areas before rush hour, we park idle ambulances near accident hotspots.",
        accent=VIOLET
    )

    add_speaker_notes(s13, """
Goal 7 turns those hotspot predictions into action. Instead of leaving idle ambulances parked at one central base, we use the Hungarian algorithm to match each free ambulance one-to-one with a high-demand hotspot.
Think of it like ride-sharing apps positioning drivers near busy areas ahead of time. This cuts standby response distance by 47.4 percent.
""")

    # =========================================================================
    # SLIDE 14: OBJECTIVE 8 & VERIFIED PROOF (92 TESTS + BENCHMARKS)
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    hdr14 = add_header(s14, "Objective 8 & Proof: Clean Design, 92 Tests & Real Benchmarks", "Goal 8  •  Verification & Quality", 14, accent=EMERALD)

    v_top = add_card_text(
        s14, Inches(0.65), Inches(1.3), Inches(5.45), Inches(2.65),
        "CLEAN OBJECT-ORIENTED DESIGN",
        [
            ("Clear Models", "Ambulance, Hospital, Incident, RoadNetwork & DispatchEngine."),
            ("Safe State Rules", "An ambulance can't jump straight from 'En Route' to 'Idle' by mistake."),
            ("Easy to Extend", "New cities, roads, or hospitals plug in cleanly."),
        ],
        accent=CYAN, heading_size=12.5, body_size=11.5
    )

    v_bot = add_card_text(
        s14, Inches(0.65), Inches(4.15), Inches(5.45), Inches(2.75),
        "VERIFIED NUMBERS (MEASURED LIVE)",
        [
            ("92 / 92 Pytest Passed", "Zero failures across routing, weather, queue & clustering."),
            ("0.15 ms Route Engine", "Average decision time across 300 benchmark runs."),
            ("6.5% Faster ETA", "2.9 min vs. 3.1 min naive across 499 traffic & closure trials."),
        ],
        accent=EMERALD, heading_size=12.5, body_size=11.5
    )

    test_img = add_screenshot_frame(
        s14, "reports/pytest_output.png",
        Inches(6.35), Inches(1.3), Inches(6.33), Inches(5.6),
        caption="Automated Pytest Suite: All 92 Tests Passing in ~5 Seconds",
        accent=EMERALD
    )

    add_speaker_notes(s14, """
Finally, Goal 8 ensures the software is reliable and easy to maintain. We built clean object-oriented classes for ambulances, hospitals, roads, and incidents with strict state rules.
Every feature is backed by 92 automated Pytest checks—all passing with zero errors—and live benchmarks showing 0.15 millisecond routing and 6.5 percent faster arrival times across 499 traffic trials.
""")

    # =========================================================================
    # SLIDE 15: CONCLUSION & WHAT'S NEXT
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    hdr15 = add_header(s15, "Summary & Future Roadmap", "Conclusion", 15, accent=CYAN)

    sum_card = add_card_text(
        s15, Inches(0.65), Inches(1.3), Inches(5.85), Inches(3.95),
        "WHAT WE BUILT & PROVED",
        [
            ("All 8 Objectives Complete", "From 1-click call intake to AI standby placement."),
            ("Real-Time & Resilient", "Handles rain, floods, rush hour, and sudden road closures."),
            ("Hospital & Driver Ready", "Checks ICU beds + supports mid-trip severity escalations."),
            ("Tested & Benchmarked", "92/92 tests passing • 0.15 ms routing • 47.4% closer standby."),
        ],
        accent=EMERALD, heading_size=13.5, body_size=12
    )

    fut_card = add_card_text(
        s15, Inches(6.83), Inches(1.3), Inches(5.85), Inches(3.95),
        "WHERE WE CAN TAKE THIS NEXT",
        [
            ("Live GPS & OpenStreetMap", "Plug in real city highway feeds and live ambulance GPS."),
            ("Patient Vitals Streaming", "Send live ECG/oxygen data from the ambulance to the ER."),
            ("Live Hospital Bed Sync", "Connect directly to hospital EHR systems for real-time beds."),
            ("Multi-City Mutual Aid", "Coordinate backup ambulances across nearby districts."),
        ],
        accent=VIOLET, heading_size=13.5, body_size=12
    )

    thanks_banner = add_takeaway_banner(
        s15, Inches(0.65), Inches(5.52), Inches(12.03), Inches(1.32),
        "THANK YOU!  •  QUESTIONS?",
        "GitHub: https://github.com/Irfans8896/ambulance-dispatch-optimizer   |   Live Demo Video & Full Docs Available in Repo",
        accent=CYAN
    )

    add_speaker_notes(s15, """
To wrap up: we delivered all eight objectives of Problem Statement 19 in a live, tested web application—combining fast Dijkstra routing, weather and closure adaptation, hospital ICU matching, AI hotspot clustering, and Hungarian pre-positioning.
In the future, this same engine can plug directly into live city GPS feeds, ambulance IoT vitals, and hospital bed APIs.
Thank you for listening—we are happy to take any questions!
""")

    # Save to both root and docs/
    docs_path = "docs/AMBULANCE_DISPATCH_ROUTE_OPTIMIZER_PRESENTATION.pptx"
    root_path = "Ambulance_Dispatch_Route_Optimizer_Presentation.pptx"
    prs.save(docs_path)
    prs.save(root_path)
    print(f"Saved {docs_path} ({len(prs.slides)} slides)")
    print(f"Saved {root_path} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    generate_powerpoint()
