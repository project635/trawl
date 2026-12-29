#!/usr/bin/env python3
"""Render the Trawl Ventoy boot splash (1920x1080 PNG).
Dark navy / teal, nautical 'trawl net + sonar' motif, with a clear
mid-lower band left open for the GRUB boot menu."""
import cairocffi as cairo
import math

W, H = 1920, 1080
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(surf)

# --- background: vertical deep-navy gradient ---
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0.0, 0.016, 0.047, 0.090)   # #040c17
g.add_color_stop_rgb(0.55, 0.031, 0.086, 0.149)  # #081626
g.add_color_stop_rgb(1.0, 0.043, 0.125, 0.212)   # #0b2036
c.set_source(g)
c.rectangle(0, 0, W, H)
c.fill()

# --- faint trawl-net mesh (diagonal lattice), very low alpha ---
c.set_line_width(1.0)
c.set_source_rgba(0.223, 0.752, 0.784, 0.05)      # teal
step = 54
for x in range(-H, W, step):
    c.move_to(x, 0); c.line_to(x + H, H); c.stroke()
    c.move_to(x + H, 0); c.line_to(x, H); c.stroke()

# --- sonar sweep: concentric arcs from bottom-right corner ---
cx, cy = W - 120, H - 80
for i, r in enumerate(range(160, 1500, 150)):
    a = 0.14 - i * 0.012
    if a <= 0:
        break
    c.set_source_rgba(0.223, 0.752, 0.784, a)
    c.set_line_width(2.0)
    c.arc(cx, cy, r, math.pi, 1.5 * math.pi)
    c.stroke()

def centered_text(text, y, size, rgba, bold=True, spacing=0.0):
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    # measure with letter spacing
    widths = []
    total = 0
    for ch in text:
        xb, yb, w, h, xa, ya = c.text_extents(ch)
        widths.append(xa + spacing)
        total += xa + spacing
    total -= spacing
    x = (W - total) / 2.0
    c.set_source_rgba(*rgba)
    for ch, adv in zip(text, widths):
        c.move_to(x, y)
        c.show_text(ch)
        x += adv

# --- title glow then title ---
centered_text("TRAWL", 300, 190, (0.223, 0.752, 0.784, 0.22), bold=True, spacing=26)  # glow
centered_text("TRAWL", 296, 190, (0.957, 0.969, 0.984, 1.0), bold=True, spacing=24)   # white

# --- subtitle ---
centered_text("PENETRATION  TESTING  TOOLKIT", 372, 40,
              (0.561, 0.753, 0.878, 1.0), bold=False, spacing=14)

# --- accent rule under subtitle ---
c.set_source_rgba(0.223, 0.752, 0.784, 0.9)
c.set_line_width(3)
c.move_to(W/2 - 190, 404); c.line_to(W/2 + 190, 404); c.stroke()

# --- footer tags ---
c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
c.set_font_size(24)
c.set_source_rgba(0.42, 0.56, 0.69, 0.85)
c.move_to(70, H - 54); c.show_text("project635  ·  Ventoy  ·  Kali Linux 2026.4  (live-everything)")
# version right
msg = "authorized use only"
xb, yb, tw, th, xa, ya = c.text_extents(msg)
c.move_to(W - 70 - tw, H - 54); c.show_text(msg)

surf.write_to_png("/home/claude/trawl/branding/trawl-splash.png")
print("wrote trawl-splash.png", W, "x", H)
