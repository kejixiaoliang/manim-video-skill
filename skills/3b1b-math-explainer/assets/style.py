"""Original local CE style helpers; values traced in references/evidence.md."""
from manim import Text, VGroup, config, DOWN
import manimpango
BG = "#000000"
BLUE = "#58C4DD"
GREEN = "#83C167"
YELLOW = "#FFFF00"
RED = "#FC6255"
TEAL = "#5CD0B3"
GREY = "#888888"
WHITE = "#FFFFFF"
FONT = "KaiTi"

def assert_caption_separation(*content, subtitle=None):
    """Check static screen-space bounds; sample again during motion/transitions.

    The bottom 16% is the subtitle band, followed by a 3% empty gap.
    These local defaults are not official 3Blue1Brown measurements.
    For moving cameras or ASS overlays, validate projected/exported bounds too.
    """
    bottom = -config.frame_height / 2
    band_top = bottom + config.frame_height * 0.16
    content_floor = band_top + config.frame_height * 0.03
    for index, mob in enumerate(content):
        if mob.get_bottom()[1] < content_floor - 1e-6:
            raise ValueError(f"Content {index} enters subtitle band or separation gap; "
                             "attach notes to objects/sidebars or incorporate them into narration")
    if subtitle is not None:
        if (subtitle.get_bottom()[1] < bottom - 1e-6
                or subtitle.get_top()[1] > band_top + 1e-6
                or subtitle.get_left()[0] < -config.frame_width / 2
                or subtitle.get_right()[0] > config.frame_width / 2):
            raise ValueError("Subtitle must stay inside its dedicated screen-space band")

def caption(text, font=FONT):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Subtitle must be a nonempty single line")
    if any(mark in text for mark in ("\n", "\r", "\u2028", "\u2029")):
        raise ValueError("Subtitles must stay on ONE line; use separate timed cues for long sentences")
    lines = [text]
    if font not in manimpango.list_fonts():
        raise ValueError(f"Font unavailable: {font}; choose and record an installed fallback")
    group = VGroup(*(Text(line, font=font, font_size=30, color=WHITE) for line in lines))
    group.arrange([0, -1, 0], buff=0.12)
    if group.width > config.frame_width - 1:
        raise ValueError("Subtitle too wide: split into separate timed cues; NEVER wrap or shrink font size")
    if group.height > config.frame_height * 0.16:
        raise ValueError("Subtitle too tall for reserved region")
    # Fixed centre avoids a vertical jump when different glyphs have different ink bounds.
    group.move_to([0, -config.frame_height / 2 + config.frame_height * 0.08, 0])
    assert_caption_separation(subtitle=group)
    return group
