"""
PPTX exporter — converts slide deck JSON to python-pptx Presentation.
Slide size: 16:9 widescreen (10" × 5.625")
Design: Vercel design system (Helloworldlabs)
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import io

# ── Design tokens ────────────────────────────────────────────────────────────
C_INK        = RGBColor(0x17, 0x17, 0x17)
C_BODY       = RGBColor(0x4d, 0x4d, 0x4d)
C_MUTE       = RGBColor(0x88, 0x88, 0x88)
C_CANVAS     = RGBColor(0xff, 0xff, 0xff)
C_SOFT       = RGBColor(0xfa, 0xfa, 0xfa)
C_HAIRLINE   = RGBColor(0xeb, 0xeb, 0xeb)
C_ACCENT_L   = RGBColor(0x00, 0x7c, 0xf0)  # gradient left anchor
C_ACCENT_R   = RGBColor(0xf9, 0xcb, 0x28)  # gradient right anchor
C_ERROR      = RGBColor(0xee, 0x00, 0x00)
C_LINK       = RGBColor(0x00, 0x70, 0xf3)

SLIDE_W = Inches(10)
SLIDE_H = Inches(5.625)

MARGIN_X = Inches(0.65)
MARGIN_Y = Inches(0.22)
CONTENT_W = Inches(8.7)

FONT_SANS = "Inter"
FONT_MONO = "JetBrains Mono"


# ── Helpers ──────────────────────────────────────────────────────────────────
def _blank_slide(prs: Presentation):
    blank_layout = prs.slide_layouts[6]  # completely blank
    return prs.slides.add_slide(blank_layout)


def _rect(slide, x, y, w, h, fill_color=None, line_color=None, line_width=Pt(0.5)):
    shape = slide.shapes.add_shape(1, x, y, w, h)  # MSO_SHAPE_TYPE.RECTANGLE = 1
    shape.line.fill.background()
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = line_width
    else:
        shape.line.fill.background()
    return shape


def _textbox(slide, x, y, w, h, text, font_name=FONT_SANS, font_size=Pt(12),
             bold=False, color=None, align=PP_ALIGN.LEFT, word_wrap=True,
             letter_spacing=0):
    txBox = slide.shapes.add_textbox(x, y, w, h)
    tf = txBox.text_frame
    tf.word_wrap = word_wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = font_size
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    return txBox


def _accent_bar(slide):
    """3-segment gradient approximation across top."""
    seg_w = SLIDE_W // 3
    colors = [C_ACCENT_L, RGBColor(0x79, 0x28, 0xca), C_ACCENT_R]
    for i, c in enumerate(colors):
        _rect(slide, x=seg_w * i, y=Emu(0), w=seg_w + Emu(5000), h=Inches(0.045), fill_color=c)


def _top_bar(slide, chapter_label: str):
    """Chapter label (mono, left) + Helloworldlabs logo (right)."""
    _textbox(slide,
             x=MARGIN_X, y=Inches(0.1), w=Inches(5), h=Inches(0.22),
             text=chapter_label, font_name=FONT_MONO, font_size=Pt(9),
             color=C_MUTE)
    _textbox(slide,
             x=Inches(7.8), y=Inches(0.1), w=Inches(2), h=Inches(0.22),
             text="Helloworldlabs", font_name=FONT_SANS, font_size=Pt(10),
             bold=True, color=C_INK, align=PP_ALIGN.RIGHT)


def _title_block(slide, title: str, subtitle: str):
    """Fixed-position title + subtitle below accent bar and top bar."""
    _rect(slide,
          x=MARGIN_X, y=Inches(0.38), w=CONTENT_W, h=Inches(0.01),
          fill_color=C_HAIRLINE)
    _textbox(slide,
             x=MARGIN_X, y=Inches(0.42), w=CONTENT_W, h=Inches(0.52),
             text=title, font_name=FONT_SANS, font_size=Pt(22),
             bold=True, color=C_INK)
    _textbox(slide,
             x=MARGIN_X, y=Inches(0.94), w=CONTENT_W, h=Inches(0.28),
             text=subtitle, font_name=FONT_SANS, font_size=Pt(11),
             color=C_MUTE)
    _rect(slide,
          x=MARGIN_X, y=Inches(1.22), w=CONTENT_W, h=Inches(0.01),
          fill_color=C_HAIRLINE)


def _bottom_bar(slide, slide_num: int, total: int, course_title: str, note: str = ""):
    """Fixed bottom: optional note (left) + slide counter (right)."""
    _rect(slide,
          x=MARGIN_X, y=Inches(5.27), w=CONTENT_W, h=Inches(0.01),
          fill_color=C_SOFT)
    if note:
        _textbox(slide,
                 x=MARGIN_X, y=Inches(5.3), w=Inches(6), h=Inches(0.22),
                 text=note, font_name=FONT_MONO, font_size=Pt(8), color=C_MUTE)
    counter = f"{slide_num} / {total}  ·  {course_title}"
    _textbox(slide,
             x=Inches(5.5), y=Inches(5.3), w=Inches(4.2), h=Inches(0.22),
             text=counter, font_name=FONT_MONO, font_size=Pt(8),
             color=C_MUTE, align=PP_ALIGN.RIGHT)


def _bullet_list(slide, points: list, x, y, w, h):
    txBox = slide.shapes.add_textbox(x, y, w, h)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, pt in enumerate(points):
        p = tf.add_paragraph() if i > 0 else tf.paragraphs[0]
        p.space_before = Pt(3)
        run = p.add_run()
        run.text = f"• {pt}"
        run.font.name = FONT_SANS
        run.font.size = Pt(11)
        run.font.color.rgb = C_BODY


def _insight_box(slide, text: str, x, y, w):
    h = Inches(0.55)
    _rect(slide, x=x, y=y, w=Inches(0.03), h=h, fill_color=C_INK)
    _rect(slide, x=x + Inches(0.03), y=y, w=w - Inches(0.03), h=h, fill_color=C_SOFT)
    _textbox(slide,
             x=x + Inches(0.1), y=y + Inches(0.04), w=w - Inches(0.15), h=h - Inches(0.08),
             text=f"// key insight   {text}", font_name=FONT_MONO,
             font_size=Pt(8.5), color=C_INK)


def _code_box(slide, code: str, x, y, w, h):
    _rect(slide, x=x, y=y, w=w, h=h, fill_color=C_INK)
    txBox = slide.shapes.add_textbox(
        x + Inches(0.18), y + Inches(0.12),
        w - Inches(0.36), h - Inches(0.24)
    )
    tf = txBox.text_frame
    tf.word_wrap = False
    lines = code.split("\n")[:14]
    for i, line in enumerate(lines):
        p = tf.add_paragraph() if i > 0 else tf.paragraphs[0]
        run = p.add_run()
        run.text = line if line else " "
        run.font.name = FONT_MONO
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor(0xeb, 0xeb, 0xeb)


# ── Slide builders ────────────────────────────────────────────────────────────
def _build_cover(slide_obj, slide: dict, chapter_label: str,
                 slide_num: int, total: int, course_title: str):
    pptx_slide = slide_obj
    _accent_bar(pptx_slide)
    _top_bar(pptx_slide, chapter_label)

    # Large title centred vertically
    _textbox(pptx_slide,
             x=MARGIN_X, y=Inches(1.3), w=Inches(7), h=Inches(0.9),
             text=slide.get("title", ""), font_name=FONT_SANS,
             font_size=Pt(30), bold=True, color=C_INK)
    _textbox(pptx_slide,
             x=MARGIN_X, y=Inches(2.2), w=Inches(7), h=Inches(0.35),
             text=slide.get("subtitle", ""), font_name=FONT_SANS,
             font_size=Pt(13), color=C_BODY)

    # What you'll learn
    points = slide.get("body_points", [])
    if points:
        _textbox(pptx_slide,
                 x=MARGIN_X, y=Inches(2.7), w=Inches(7), h=Inches(0.22),
                 text="이번 챕터에서 배울 것", font_name=FONT_MONO,
                 font_size=Pt(8.5), color=C_MUTE)
        _bullet_list(pptx_slide, points,
                     x=MARGIN_X, y=Inches(2.95), w=Inches(7), h=Inches(1.6))

    _bottom_bar(pptx_slide, slide_num, total, course_title,
                slide.get("bottom_note", ""))


def _build_concept(pptx_slide, slide: dict, chapter_label: str,
                   slide_num: int, total: int, course_title: str):
    _accent_bar(pptx_slide)
    _top_bar(pptx_slide, chapter_label)
    _title_block(pptx_slide, slide.get("title", ""), slide.get("subtitle", ""))

    points = slide.get("body_points", [])
    has_code = bool(slide.get("code_block", "").strip())

    if has_code:
        _bullet_list(pptx_slide, points,
                     x=MARGIN_X, y=Inches(1.32), w=Inches(4.0), h=Inches(2.8))
        _code_box(pptx_slide, slide.get("code_block", ""),
                  x=Inches(4.9), y=Inches(1.32), w=Inches(4.45), h=Inches(2.8))
    else:
        _bullet_list(pptx_slide, points,
                     x=MARGIN_X, y=Inches(1.32), w=CONTENT_W, h=Inches(2.5))

    insight = slide.get("key_insight", "")
    if insight:
        _insight_box(pptx_slide, insight,
                     x=MARGIN_X, y=Inches(4.6), w=CONTENT_W)

    _bottom_bar(pptx_slide, slide_num, total, course_title,
                slide.get("bottom_note", ""))


def _build_quiz(pptx_slide, slide: dict, chapter_label: str,
                slide_num: int, total: int, course_title: str):
    _accent_bar(pptx_slide)
    _top_bar(pptx_slide, chapter_label)
    _title_block(pptx_slide, slide.get("title", ""), slide.get("subtitle", ""))

    question = slide.get("quiz_question", "")
    _textbox(pptx_slide,
             x=MARGIN_X, y=Inches(1.35), w=Inches(4.5), h=Inches(0.8),
             text=question, font_name=FONT_SANS, font_size=Pt(12),
             bold=True, color=C_INK)

    hint = slide.get("key_insight", "")
    if hint:
        _insight_box(pptx_slide, hint, x=MARGIN_X, y=Inches(2.25), w=Inches(4.5))

    options = slide.get("quiz_options", [])
    labels = ["A", "B", "C", "D"]
    opt_x = Inches(5.1)
    for i, opt in enumerate(options[:4]):
        oy = Inches(1.35) + Inches(i * 0.82)
        _rect(pptx_slide, x=opt_x, y=oy, w=Inches(4.2), h=Inches(0.6),
              fill_color=C_SOFT, line_color=C_HAIRLINE, line_width=Pt(0.75))
        _textbox(pptx_slide,
                 x=opt_x + Inches(0.12), y=oy + Inches(0.08),
                 w=Inches(3.9), h=Inches(0.44),
                 text=f"{labels[i]}   {opt}", font_name=FONT_SANS,
                 font_size=Pt(10.5), color=C_BODY)

    _bottom_bar(pptx_slide, slide_num, total, course_title,
                slide.get("bottom_note", ""))


def _build_summary(pptx_slide, slide: dict, chapter_label: str,
                   slide_num: int, total: int, course_title: str):
    _accent_bar(pptx_slide)
    _top_bar(pptx_slide, chapter_label)
    _title_block(pptx_slide, slide.get("title", ""), slide.get("subtitle", ""))

    points = slide.get("body_points", [])
    mid = (len(points) + 1) // 2
    left, right = points[:mid], points[mid:]

    _bullet_list(pptx_slide, left,
                 x=MARGIN_X, y=Inches(1.32), w=Inches(4.2), h=Inches(3.2))
    if right:
        _bullet_list(pptx_slide, right,
                     x=Inches(5.15), y=Inches(1.32), w=Inches(4.2), h=Inches(3.2))

    note = slide.get("bottom_note", "")
    if note:
        _textbox(pptx_slide,
                 x=MARGIN_X, y=Inches(4.6), w=CONTENT_W, h=Inches(0.35),
                 text=f"// 다음 챕터: {note}", font_name=FONT_MONO,
                 font_size=Pt(8.5), color=C_MUTE)

    _bottom_bar(pptx_slide, slide_num, total, course_title, "")


# ── Dispatcher ────────────────────────────────────────────────────────────────
_BUILDERS = {
    "cover":   _build_cover,
    "concept": _build_concept,
    "example": _build_concept,   # same layout, code_block present
    "quiz":    _build_quiz,
    "summary": _build_summary,
}


# ── Public API ────────────────────────────────────────────────────────────────
def deck_to_pptx(deck: dict) -> bytes:
    """Convert deck JSON → PPTX bytes (ready for st.download_button)."""
    prs = Presentation()
    prs.slide_width  = SLIDE_W
    prs.slide_height = SLIDE_H

    course_title = deck.get("course_title", "")
    chapters     = deck.get("chapters", [])

    # count total slides
    total = sum(len(ch.get("slides", [])) for ch in chapters)
    global_n = 0

    for ch in chapters:
        chapter_label = ch.get("chapter_label", "")
        for slide in ch.get("slides", []):
            global_n += 1
            pptx_slide = _blank_slide(prs)

            # white background
            _rect(pptx_slide, x=Emu(0), y=Emu(0),
                  w=SLIDE_W, h=SLIDE_H, fill_color=C_CANVAS)

            stype   = slide.get("slide_type", "concept")
            builder = _BUILDERS.get(stype, _build_concept)
            builder(pptx_slide, slide, chapter_label, global_n, total, course_title)

    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.getvalue()
