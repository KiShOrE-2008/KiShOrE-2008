"""Shared look for every generated SVG: the portfolio site's oscilloscope, in paper and orange."""
import base64
from pathlib import Path
from xml.sax.saxutils import escape as esc

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# On paper
PAPER = "#F1EEE6"
PANEL = "#E7E3D8"
INK = "#15140F"
MUTED = "#5A574E"
RULE = "#CFC9BA"
ACCENT = "#D9431A"
ACCENT_TEXT = "#B83510"  # Deep enough for small text on paper.

# On the dark band
BAND = "#15140F"
BAND_CARD = "#1F1E19"
BAND_RULE = "#3A3933"
LIGHT = "#EBE7DC"
LIGHT_MUTED = "#A8A498"
GLOW = "#FF6B3D"

FONTS = {"Cond": ("plex-cond", 700), "Mono": ("plex-mono", 400), "MonoM": ("plex-mono-medium", 500)}


def style(extra="", fonts=FONTS):
    faces = ""
    for family in fonts:
        file, weight = FONTS[family]
        data = base64.b64encode((ROOT / "scripts" / "fonts" / f"{file}.woff2").read_bytes()).decode()
        faces += f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff2;base64,{data}) format('woff2')}}\n"
    return f"""<style>
{faces}text{{font-family:Mono,'Courier New',monospace;fill:{INK}}}
.m{{font-family:MonoM,'Courier New',monospace;font-weight:500}}
.c{{font-family:Cond,'Arial Narrow',sans-serif;font-weight:700}}
{extra}</style>"""


def svg(w, h, body, label, extra="", fonts=FONTS):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{esc(label)}">{style(extra, fonts)}{body}</svg>')


def panel(w, h, fill=PAPER, edge=RULE):
    return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="6" fill="{fill}" stroke="{edge}"/>'
