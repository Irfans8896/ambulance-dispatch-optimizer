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
def _insert_slide_xml_ordered(slide_elm, new_elm, tag_name):
    """Insert <p:transition> or <p:timing> in ECMA-376 CT_Slide order:
    cSld -> clrMapOvr -> transition -> timing -> extLst
    """
    for existing in list(slide_elm):
        if existing.tag.endswith(f"}}{tag_name}"):
            slide_elm.remove(existing)

    after_tags = ["cSld", "clrMapOvr"]
    if tag_name == "timing":
        after_tags.append("transition")

    insert_idx = 0
    for idx, child in enumerate(list(slide_elm)):
        local = child.tag.split("}")[-1]
        if local in after_tags:
            insert_idx = idx + 1
    slide_elm.insert(insert_idx, new_elm)


def add_slide_transition(slide, style="fade"):
    """Attach a smooth native PowerPoint transition to the slide."""
    if style == "push_left":
        inner = '<p:push dir="l"/>'
    elif style == "wipe_right":
        inner = '<p:wipe dir="r"/>'
    elif style == "cover_left":
        inner = '<p:cover dir="l"/>'
    else:
        inner = '<p:fade thruBlk="0"/>'

    xml = f'<p:transition {nsdecls("p")} spd="med">{inner}</p:transition>'
    _insert_slide_xml_ordered(slide._element, parse_xml(xml), "transition")


def add_entrance_animations(slide, groups):
    """Attach smooth staggered entrance animations (auto-play on slide open).

    groups: list of (shape_or_list, effect, delay_ms, dur_ms)
      effect: 'fade' | 'float_up' | 'slide_right' | 'slide_left' | 'wipe_right' | 'zoom_in'
    """
    if not groups:
        return

    nid = 2
    def next_id():
        nonlocal nid
        val = nid
        nid += 1
        return val

    par_blocks = []
    build_items = []

    for g_idx, (targets, effect, delay_ms, dur_ms) in enumerate(groups):
        shapes = targets if isinstance(targets, (list, tuple)) else [targets]
        shapes = [s for s in shapes if s is not None]
        if not shapes:
            continue

        node_type = "afterPrev" if g_idx == 0 else "withPrev"
        shape_pars = []

        for s_idx, shp in enumerate(shapes):
            spid = shp.shape_id
            build_items.append(f'<p:bldP spid="{spid}" grpId="0"/>')
            c_id = next_id()
            s_id = next_id()
            e_id = next_id()

            # Ensure shape starts hidden and becomes visible when effect begins
            set_vis = (
                f'<p:set><p:cBhvr><p:cTn id="{s_id}" dur="1" fill="hold">'
                f'<p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                f'</p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
                f'<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
                f'</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
            )

            if effect == "wipe_right":
                anim_body = (
                    f'<p:animEffect transition="in" filter="wipe(right)">'
                    f'<p:cBhvr><p:cTn id="{e_id}" dur="{dur_ms}" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
                    f'</p:animEffect>'
                )
            elif effect == "float_up":
                m_id = next_id()
                anim_body = (
                    f'<p:animEffect transition="in" filter="fade">'
                    f'<p:cBhvr><p:cTn id="{e_id}" dur="{dur_ms}" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
                    f'</p:animEffect>'
                    f'<p:anim calcmode="lin" valueType="num">'
                    f'<p:cBhvr additive="base"><p:cTn id="{m_id}" dur="{dur_ms}" decel="65000" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
                    f'<p:attrNameLst><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'<p:tavLst>'
                    f'<p:tav tm="0"><p:val><p:strVal val="#ppt_y+0.035"/></p:val></p:tav>'
                    f'<p:tav tm="100000"><p:val><p:strVal val="#ppt_y"/></p:val></p:tav>'
                    f'</p:tavLst></p:anim>'
                )
            elif effect == "slide_right":
                m_id = next_id()
                anim_body = (
                    f'<p:animEffect transition="in" filter="fade">'
                    f'<p:cBhvr><p:cTn id="{e_id}" dur="{dur_ms}" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
                    f'</p:animEffect>'
                    f'<p:anim calcmode="lin" valueType="num">'
                    f'<p:cBhvr additive="base"><p:cTn id="{m_id}" dur="{dur_ms}" decel="65000" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
                    f'<p:attrNameLst><p:attrName>ppt_x</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'<p:tavLst>'
                    f'<p:tav tm="0"><p:val><p:strVal val="#ppt_x-0.045"/></p:val></p:tav>'
                    f'<p:tav tm="100000"><p:val><p:strVal val="#ppt_x"/></p:val></p:tav>'
                    f'</p:tavLst></p:anim>'
                )
            elif effect == "slide_left":
                m_id = next_id()
                anim_body = (
                    f'<p:animEffect transition="in" filter="fade">'
                    f'<p:cBhvr><p:cTn id="{e_id}" dur="{dur_ms}" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
                    f'</p:animEffect>'
                    f'<p:anim calcmode="lin" valueType="num">'
                    f'<p:cBhvr additive="base"><p:cTn id="{m_id}" dur="{dur_ms}" decel="65000" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
                    f'<p:attrNameLst><p:attrName>ppt_x</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'<p:tavLst>'
                    f'<p:tav tm="0"><p:val><p:strVal val="#ppt_x+0.045"/></p:val></p:tav>'
                    f'<p:tav tm="100000"><p:val><p:strVal val="#ppt_x"/></p:val></p:tav>'
                    f'</p:tavLst></p:anim>'
                )
            elif effect == "zoom_in":
                sc_id = next_id()
                anim_body = (
                    f'<p:animEffect transition="in" filter="fade">'
                    f'<p:cBhvr><p:cTn id="{e_id}" dur="{dur_ms}" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
                    f'</p:animEffect>'
                    f'<p:animScale>'
                    f'<p:cBhvr><p:cTn id="{sc_id}" dur="{dur_ms}" decel="60000" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
                    f'<p:from x="93000" y="93000"/><p:to x="100000" y="100000"/>'
                    f'</p:animScale>'
                )
            else:  # fade
                anim_body = (
                    f'<p:animEffect transition="in" filter="fade">'
                    f'<p:cBhvr><p:cTn id="{e_id}" dur="{dur_ms}" fill="hold"/>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
                    f'</p:animEffect>'
                )

            item_node_type = node_type if s_idx == 0 else "withPrev"
            item_delay = delay_ms if s_idx == 0 else 0
            shape_pars.append(
                f'<p:par><p:cTn id="{c_id}" presetID="10" presetClass="entr" presetSubtype="0" '
                f'fill="hold" grpId="0" nodeType="{item_node_type}">'
                f'<p:stCondLst><p:cond delay="{item_delay}"/></p:stCondLst>'
                f'<p:childTnLst>{set_vis}{anim_body}</p:childTnLst>'
                f'</p:cTn></p:par>'
            )

        par_blocks.extend(shape_pars)

    grp_id = next_id()
    outer_id = next_id()
    seq_id = next_id()
    timing_xml = (
        f'<p:timing {nsdecls("p")}>'
        f'<p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
        f'<p:childTnLst><p:seq concurrent="1" nextAc="seek">'
        f'<p:cTn id="{seq_id}" dur="indefinite" nodeType="mainSeq">'
        f'<p:childTnLst><p:par><p:cTn id="{outer_id}" fill="hold">'
        f'<p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'
        f'<p:childTnLst><p:par><p:cTn id="{grp_id}" fill="hold">'
        f'<p:stCondLst><p:cond delay="0"/></p:stCondLst>'
        f'<p:childTnLst>{"".join(par_blocks)}</p:childTnLst>'
        f'</p:cTn></p:par></p:childTnLst>'
        f'</p:cTn></p:par></p:childTnLst>'
        f'</p:cTn>'
        f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
        f'</p:seq></p:childTnLst>'
        f'</p:cTn></p:par></p:tnLst>'
        f'<p:bldLst>{"".join(build_items)}</p:bldLst>'
        f'</p:timing>'
    )
    _insert_slide_xml_ordered(slide._element, parse_xml(timing_xml), "timing")


# =============================================================================
# UI COMPONENT HELPERS
# =============================================================================
def set_bg(slide, color=BG_DARK):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_speaker_notes(slide, text):
    notes = slide.notes_slide
    tf = notes.notes_text_frame
    tf.text = text.strip()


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

    add_slide_transition(s1, "fade")
    add_entrance_animations(s1, [
        ([top_bar, badge], "fade", 0, 450),
        (title_box, "float_up", 150, 550),
        (pillar_groups[0], "zoom_in", 300, 450),
        (pillar_groups[1], "zoom_in", 420, 450),
        (pillar_groups[2], "zoom_in", 540, 450),
        (pillar_groups[3], "zoom_in", 660, 450),
        (c1 + c2, "float_up", 780, 500),
    ])
    add_speaker_notes(s1, """
Welcome everyone. Today we are presenting our project: the Ambulance Dispatch and Route Optimizer, built for Problem Statement 19.
In simple words, our system helps emergency operators send the fastest available ambulance to a patient and route it to the best hospital with an open ICU bed — even when roads are flooded, jammed, or closed.
""")

    # =========================================================================
    # SLIDE 2: WHAT PROBLEM ARE WE SOLVING? (PLAIN-ENGLISH FLOW)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    hdr2 = add_header(s2, "Why This Project Matters: Every Second Saves a Life", "The Real-World Problem", 2, accent=CORAL)

    p_card = add_card_text(
        s2, Inches(0.65), Inches(1.3), Inches(5.85), Inches(2.55),
        "WITHOUT SMART DISPATCH (OLD WAY)",
        [
            ("Guesswork Picking", "Nearest straight-line ambulance may be stuck in traffic."),
            ("Blind Routing", "Static maps ignore flooded or blocked city roads."),
            ("Wrong Hospital", "Arriving at a full ER or one without a Cardiac ICU wastes time."),
            ("Idle Waiting", "Empty ambulances sit randomly instead of near hotspots."),
        ],
        accent=CORAL, heading_size=13, body_size=11.5
    )

    s_card = add_card_text(
        s2, Inches(6.83), Inches(1.3), Inches(5.85), Inches(2.55),
        "WITH OUR OPTIMIZER (SMART WAY)",
        [
            ("True Travel Time", "Picks the ambulance that arrives fastest by actual road."),
            ("Live Weather & Closures", "Avoids closed streets and adjusts ETAs for rain or flood."),
            ("Hospital Bed Check", "Matches patient severity to a hospital with open specialist beds."),
            ("AI Pre-Positioning", "Places free ambulances near past accident zones before calls arrive."),
        ],
        accent=EMERALD, heading_size=13, body_size=11.5
    )

    # 4-Step Simple Flow
    steps = [
        ("STEP 1", "Call Arrives", "Pin location & set urgency (1 to 5)", CORAL),
        ("STEP 2", "Pick Ambulance", "Find fastest free unit on road", CYAN),
        ("STEP 3", "Find Best Route", "Skip blocked & flooded streets", AMBER),
        ("STEP 4", "Reach Right ICU", "Confirm bed & guide driver live", EMERALD),
    ]
    step_cards = []
    for i, (st, ttl, sub, col) in enumerate(steps):
        x = Inches(0.65 + i * 3.1)
        step_cards.append(add_card_text(
            s2, x, Inches(4.15), Inches(2.85), Inches(1.85),
            st, [(ttl, sub)], accent=col, bg=BG_SUBCARD, heading_size=10.5, body_size=11
        ))

    banner2 = add_takeaway_banner(
        s2, Inches(0.65), Inches(6.22), Inches(12.03), Inches(0.72),
        "SIMPLE SUMMARY",
        "Instead of guessing by distance, our app acts like an emergency GPS + hospital matcher + fleet planner in one screen.",
        accent=CYAN
    )

    add_slide_transition(s2, "fade")
    add_entrance_animations(s2, [
        (hdr2, "fade", 0, 350),
        (p_card, "slide_right", 150, 480),
        (s_card, "slide_left", 250, 480),
        (step_cards[0], "float_up", 400, 420),
        (step_cards[1], "float_up", 520, 420),
        (step_cards[2], "float_up", 640, 420),
        (step_cards[3], "float_up", 760, 420),
        (banner2, "fade", 900, 400),
    ])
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

    add_slide_transition(s3, "push_left")
    add_entrance_animations(s3, [
        (hdr3, "fade", 0, 350),
        (obj_cards[0] + obj_cards[1], "float_up", 150, 420),
        (obj_cards[2] + obj_cards[3], "float_up", 300, 420),
        (obj_cards[4] + obj_cards[5], "float_up", 450, 420),
        (obj_cards[6] + obj_cards[7], "float_up", 600, 420),
    ])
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

    add_slide_transition(s4, "fade")
    add_entrance_animations(s4, [
        (hdr4, "fade", 0, 350),
        (l1, "slide_right", 150, 420),
        (l2, "slide_right", 300, 420),
        (l3, "slide_right", 450, 420),
        (arch_img, "zoom_in", 400, 550),
    ])
    add_speaker_notes(s4, """
Think of the software in three simple layers.
First is what users see: the live city map for dispatchers and a dedicated screen for ambulance drivers.
Second is the Python brain that runs Dijkstra's routing, weather checks, and AI clustering.
Third is the SQLite database that keeps ambulance locations, hospital beds, and road conditions synced in real time.
""")

    # =========================================================================
    # SLIDE 5: OBJECTIVE 1 — EMERGENCY CALL INTAKE & WAITING QUEUE
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    hdr5 = add_header(s5, "Objective 1: Fast Emergency Intake & Smart Waiting Queue", "Goal 1  •  Incident Intake", 5, accent=CORAL)

    o1_top = add_card_text(
        s5, Inches(0.65), Inches(1.3), Inches(5.45), Inches(2.75),
        "HOW A CALL IS ENTERED",
        [
            ("Click or Preset", "Click any street on the map or pick an area like Gandhi Chowk."),
            ("Severity Score (1–5)", "Level 1 = minor injury, Level 5 = fatal / cardiac arrest."),
            ("Injury Type", "Tag Cardiac, Trauma, Burn, or Pediatric so the right ER prepares."),
        ],
        accent=CORAL, heading_size=12.5, body_size=11.5
    )

    o1_bot = add_card_text(
        s5, Inches(0.65), Inches(4.22), Inches(5.45), Inches(2.68),
        "WHAT IF ALL AMBULANCES ARE BUSY?",
        [
            ("Priority Queue", "New calls never get lost — they enter a smart waiting list."),
            ("Most Urgent First", "A Level 5 emergency jumps ahead of a Level 2 call."),
            ("Auto-Dispatch", "The moment a unit finishes or Admin Surge adds one, it launches."),
        ],
        accent=AMBER, heading_size=12.5, body_size=11.5
    )

    triage_img = add_screenshot_frame(
        s5, "reports/dispatches_triage.png",
        Inches(6.35), Inches(1.3), Inches(6.33), Inches(5.6),
        caption="Live Dispatch Table: Active Trips, Severity Badges & Waiting Queue",
        accent=CORAL
    )

    add_slide_transition(s5, "fade")
    add_entrance_animations(s5, [
        (hdr5, "fade", 0, 350),
        (o1_top, "float_up", 150, 450),
        (o1_bot, "float_up", 320, 450),
        (triage_img, "zoom_in", 420, 550),
    ])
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

    add_slide_transition(s6, "push_left")
    add_entrance_animations(s6, [
        (hdr6, "fade", 0, 350),
        (k1, "zoom_in", 150, 420),
        (k2, "zoom_in", 270, 420),
        (k3, "zoom_in", 390, 420),
        (comp_left, "slide_right", 520, 450),
        (comp_right, "slide_left", 600, 450),
        (b6, "fade", 750, 400),
    ])
    add_speaker_notes(s6, """
Goal 2 is choosing the best ambulance. Instead of measuring a straight line on the map, we check real driving time on open roads.
If a nearby ambulance is blocked by a closed road or heavy jam, our system automatically picks a slightly farther unit that can get there faster. Across 499 test scenarios, smart selection changed the winning ambulance 19 times.
""")

    # =========================================================================
    # SLIDE 7: OBJECTIVE 3 — FASTEST ROUTE VIA DIJKSTRA'S ALGORITHM
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    hdr7 = add_header(s7, "Objective 3: Finding the Fastest Route (Dijkstra's Algorithm)", "Goal 3  •  Shortest Path Routing", 7, accent=BLUE)

    d_card = add_card_text(
        s7, Inches(0.65), Inches(1.3), Inches(5.45), Inches(3.05),
        "HOW DIJKSTRA WORKS (IN PLAIN WORDS)",
        [
            ("City as a Graph", "6 major Nandyal junctions connected by 9 two-way roads."),
            ("Cost = Driving Time", "Each road's cost grows if there is traffic, rain, or flooding."),
            ("Step-by-Step Search", "Explores quickest road hops outward—just like Google Maps."),
            ("Route Inspector", "Shows the exact junction-by-junction path & ETA on screen."),
        ],
        accent=BLUE, heading_size=12.5, body_size=11.5
    )

    d_stat = add_card_text(
        s7, Inches(0.65), Inches(4.55), Inches(5.45), Inches(2.35),
        "BUILT FROM SCRATCH & SUPER FAST",
        [
            ("0.15 ms Average", "Computes all ambulance & hospital routes in under a millisecond."),
            ("Two-Leg Trip", "Leg 1: Station -> Patient.  Leg 2: Patient -> Best Hospital."),
            ("CSV Export", "One click downloads the full route log for hospital records."),
        ],
        accent=EMERALD, heading_size=12.5, body_size=11.5
    )

    map_img = add_screenshot_frame(
        s7, "reports/gis_dispatch_map.png",
        Inches(6.35), Inches(1.3), Inches(6.33), Inches(5.6),
        caption="Live Leaflet GIS Map: Animated Ambulance Path & Route Inspector",
        accent=BLUE
    )

    add_slide_transition(s7, "fade")
    add_entrance_animations(s7, [
        (hdr7, "fade", 0, 350),
        (d_card, "float_up", 150, 450),
        (d_stat, "float_up", 320, 450),
        (map_img, "zoom_in", 420, 550),
    ])
    add_speaker_notes(s7, """
Goal 3 is finding the quickest road path. We model Nandyal's road network as junctions and connecting streets, where each street has a travel-time weight.
Our custom Dijkstra algorithm checks the fastest road hops in just 0.15 milliseconds and draws both legs of the trip—ambulance to patient, and patient to hospital—right on the live map.
""")

    # =========================================================================
    # SLIDE 8: OBJECTIVE 4A — LIVE TRAFFIC & ROAD CLOSURES
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    hdr8 = add_header(s8, "Objective 4A: Handling Traffic Jams & Road Closures Live", "Goal 4  •  Dynamic Road Conditions", 8, accent=AMBER)

    t1 = add_card_text(
        s8, Inches(0.65), Inches(1.3), Inches(3.85), Inches(2.7),
        "1. LIVE TRAFFIC LEVELS",
        [
            ("Low Traffic (1.0x)", "Normal free-flowing speed."),
            ("Medium Traffic (1.5x)", "Moderate city slowdown."),
            ("Heavy Traffic (2.5x)", "Major congestion—route avoids it."),
        ],
        accent=AMBER, heading_size=12.5, body_size=11.5
    )

    t2 = add_card_text(
        s8, Inches(4.74), Inches(1.3), Inches(3.85), Inches(2.7),
        "2. INSTANT ROAD CLOSURES",
        [
            ("Mark Road Closed", "Accidents or construction block a street in 1 click."),
            ("Removed from Graph", "Dijkstra treats closed edges as impassable walls."),
            ("Zero Dead-Ends", "Never sends an ambulance onto a blocked road."),
        ],
        accent=CORAL, heading_size=12.5, body_size=11.5
    )

    t3 = add_card_text(
        s8, Inches(8.83), Inches(1.3), Inches(3.85), Inches(2.7),
        "3. MID-TRIP REROUTING",
        [
            ("Already Moving?", "If a road closes while en route, we don't panic."),
            ("Anchor & Divert", "Locks onto the ambulance's current junction."),
            ("New Detour Drawn", "Automatically switches to a clear alternate street."),
        ],
        accent=EMERALD, heading_size=12.5, body_size=11.5
    )

    flow8 = add_card_text(
        s8, Inches(0.65), Inches(4.25), Inches(12.03), Inches(1.75),
        "EXAMPLE IN ACTION: WHAT HAPPENS WHEN A ROAD CLOSES MID-RIDE?",
        [
            ("Before Closure", "Ambulance takes Junction 1 -> Junction 4 -> Junction 5 -> Hospital (2.8 min)."),
            ("Road 4–5 Closes", "Operator marks Road 4–5 as Closed -> Graph immediately drops edge 4–5."),
            ("Live Reroute", "System detects active trip on 4–5 and smoothly diverts via Junction 3 -> Hospital."),
        ],
        accent=CYAN, bg=BG_SUBCARD, heading_size=12.5, body_size=11.5
    )

    b8 = add_takeaway_banner(
        s8, Inches(0.65), Inches(6.22), Inches(12.03), Inches(0.72),
        "REAL IMPACT",
        "Across 499 traffic & closure trials, live rerouting changed the route 25 times and cut average ETA by 6.5% (3.1m -> 2.9m).",
        accent=EMERALD
    )

    add_slide_transition(s8, "push_left")
    add_entrance_animations(s8, [
        (hdr8, "fade", 0, 350),
        (t1, "float_up", 150, 420),
        (t2, "float_up", 280, 420),
        (t3, "float_up", 410, 420),
        (flow8, "slide_right", 560, 480),
        (b8, "fade", 740, 400),
    ])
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

    add_slide_transition(s9, "fade")
    add_entrance_animations(s9, [
        (hdr9, "fade", 0, 350),
        (w_cards[0], "zoom_in", 150, 400),
        (w_cards[1], "zoom_in", 270, 400),
        (w_cards[2], "zoom_in", 390, 400),
        (w_cards[3], "zoom_in", 510, 400),
        (w_left, "slide_right", 650, 450),
        (w_right, "slide_left", 650, 450),
        (b9, "fade", 850, 400),
    ])
    add_speaker_notes(s9, """
Road closures aren't the only delay—weather and rush hour matter too.
Our system includes one-click weather modes: Clear, Rain at 1.4x, Monsoon Flood at 2.2x, plus a Rush Hour toggle at 1.3x.
When flood conditions are turned on, every road weight updates instantly, flood warnings appear, and active trips recalculate realistic arrival times.
""")

    # =========================================================================
    # SLIDE 10: OBJECTIVE 5A — CAPABILITY-AWARE HOSPITAL MATCHING
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    hdr10 = add_header(s10, "Objective 5A: Choosing the Right Hospital (Not Just the Closest)", "Goal 5  •  Hospital Matching", 10, accent=EMERALD)

    h_left = add_card_text(
        s10, Inches(0.65), Inches(1.3), Inches(5.85), Inches(3.2),
        "3 THINGS CHECKED BEFORE ROUTING",
        [
            ("1. Medical Specialty", "Heart attack -> Cardiac ICU. Accident -> Trauma. Burns -> Burn Unit."),
            ("2. Open ICU Beds", "Never sends a critical patient to a hospital with 0 free beds."),
            ("3. Total Travel Time", "Balances hospital capability with shortest driving time."),
        ],
        accent=EMERALD, heading_size=13, body_size=12
    )

    h_right = add_card_text(
        s10, Inches(6.83), Inches(1.3), Inches(5.85), Inches(3.2),
        "4-TIER HOSPITAL NETWORK",
        [
            ("Tier 1 — Apex Multi-Specialty", "Handles Severity 4–5 Cardiac, Trauma & Critical ICU cases."),
            ("Tier 2 — Regional Trauma & Burn", "Specialized emergency & surgical care."),
            ("Tier 3 — Pediatric & Maternity", "Dedicated child & emergency maternity units."),
            ("Tier 4 — Community Clinic", "Fast care for Severity 1–2 minor injuries (keeps ICUs free!)."),
        ],
        accent=CYAN, heading_size=13, body_size=11.5
    )

    surge_card = add_card_text(
        s10, Inches(0.65), Inches(4.72), Inches(12.03), Inches(1.3),
        "MASS-CASUALTY SAFETY NET: ADMIN SURGE",
        [
            ("What if all ICU beds fill up?", "One click on 'Admin Surge' expands emergency ICU capacity across hospitals and launches a reserve ambulance."),
        ],
        accent=CORAL, bg=BG_SUBCARD, heading_size=12, body_size=11.5
    )

    b10 = add_takeaway_banner(
        s10, Inches(0.65), Inches(6.22), Inches(12.03), Inches(0.72),
        "WHY IT MATTERS",
        "Sending a cardiac patient to a clinic without a heart unit costs lives. Our matcher guarantees the right care on the first trip.",
        accent=EMERALD
    )

    add_slide_transition(s10, "push_left")
    add_entrance_animations(s10, [
        (hdr10, "fade", 0, 350),
        (h_left, "slide_right", 150, 480),
        (h_right, "slide_left", 250, 480),
        (surge_card, "float_up", 450, 450),
        (b10, "fade", 620, 400),
    ])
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

    add_slide_transition(s11, "fade")
    add_entrance_animations(s11, [
        (hdr11, "fade", 0, 350),
        (drv1, "float_up", 150, 450),
        (drv2, "float_up", 320, 450),
        (drv_img, "zoom_in", 450, 550),
    ])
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

    add_slide_transition(s12, "push_left")
    add_entrance_animations(s12, [
        (hdr12, "fade", 0, 350),
        (c_left, "float_up", 150, 450),
        (c_bot, "float_up", 320, 450),
        (ana_img, "zoom_in", 420, 550),
    ])
    add_speaker_notes(s12, """
Goal 6 uses machine learning to study past emergency calls and find where accidents happen most often.
We support two clustering methods: DBSCAN to detect dense danger zones while ignoring random one-off calls, and K-Means to divide the city into four clean coverage zones.
Dispatchers can view these clusters directly on the map alongside Chart.js graphs and heatmaps.
""")

    # =========================================================================
    # SLIDE 13: OBJECTIVE 7 — STANDBY PRE-POSITIONING (HUNGARIAN ALGORITHM)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    hdr13 = add_header(s13, "Objective 7: Smart Standby Placement (Before Calls Happen)", "Goal 7  •  Hungarian Pre-Positioning", 13, accent=VIOLET)

    k13_1 = add_kpi_card(s13, Inches(0.65), Inches(1.3), Inches(3.8), Inches(1.7), "47.4%", "Shorter Standby Distance", "Idle units sit much closer to likely emergencies", accent=EMERALD)
    k13_2 = add_kpi_card(s13, Inches(4.75), Inches(1.3), Inches(3.8), Inches(1.7), "1-TO-1", "Optimal Pairing", "Hungarian algorithm matches each unit to a zone", accent=VIOLET)
    k13_3 = add_kpi_card(s13, Inches(8.85), Inches(1.3), Inches(3.83), Inches(1.7), "10.6 ms", "Instant Fleet Plan", "Recomputes standby moves in milliseconds", accent=CYAN)

    p_left = add_card_text(
        s13, Inches(0.65), Inches(3.25), Inches(5.85), Inches(2.65),
        "THE PROBLEM WITH RANDOM PARKING",
        [
            ("All Units at Base", "If every ambulance waits at one depot, far neighborhoods wait too long."),
            ("Unbalanced Spread", "Two ambulances might accidentally cover the same street."),
            ("Slow First Response", "Response time starts only after the call comes in."),
        ],
        accent=CORAL, heading_size=12.5, body_size=11.5
    )

    p_right = add_card_text(
        s13, Inches(6.83), Inches(3.25), Inches(5.85), Inches(2.65),
        "HOW HUNGARIAN MATCHING SOLVES IT",
        [
            ("Takes AI Hotspots", "Uses the top accident zones found in Goal 6."),
            ("Matches Idle Units", "Finds the lowest-total-distance 1-to-1 assignment."),
            ("Proactive Coverage", "Ambulances wait near hotspots before the 911/108 call rings."),
        ],
        accent=EMERALD, heading_size=12.5, body_size=11.5
    )

    b13 = add_takeaway_banner(
        s13, Inches(0.65), Inches(6.15), Inches(12.03), Inches(0.75),
        "SIMPLE ANALOGY",
        "Just like ride-share apps send drivers toward busy areas before rush hour, our system parks idle ambulances near accident hotspots.",
        accent=VIOLET
    )

    add_slide_transition(s13, "fade")
    add_entrance_animations(s13, [
        (hdr13, "fade", 0, 350),
        (k13_1, "zoom_in", 150, 420),
        (k13_2, "zoom_in", 270, 420),
        (k13_3, "zoom_in", 390, 420),
        (p_left, "slide_right", 520, 450),
        (p_right, "slide_left", 600, 450),
        (b13, "fade", 750, 400),
    ])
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

    add_slide_transition(s14, "push_left")
    add_entrance_animations(s14, [
        (hdr14, "fade", 0, 350),
        (v_top, "float_up", 150, 450),
        (v_bot, "float_up", 320, 450),
        (test_img, "zoom_in", 420, 550),
    ])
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

    add_slide_transition(s15, "fade")
    add_entrance_animations(s15, [
        (hdr15, "fade", 0, 350),
        (sum_card, "slide_right", 150, 480),
        (fut_card, "slide_left", 250, 480),
        (thanks_banner, "zoom_in", 450, 500),
    ])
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
