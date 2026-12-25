#!/usr/bin/env python3
"""Deterministically render light and dark precision profile header SVGs."""

from __future__ import annotations

import html
import math
import os
from pathlib import Path
import tempfile


ROOT = Path(__file__).resolve().parents[1]
WIDTH = 820
HEIGHT = 160
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif"

PALETTES = {
    "light": {
        "filename": "assets/header.svg",
        "title": "liuyuxin · Quetzal",
        "desc": (
            "NWPU Software Engineering. Building useful software, one detail at a time. "
            "Light theme architectural precision header."
        ),
        "bg_start": "#FAF7FE",
        "bg_mid": "#FFFDFC",
        "bg_end": "#F3F8FC",
        "border": "#E4DCED",
        "top_highlight": "#FFFFFF",
        "top_highlight_opacity": "0.85",
        "eyebrow": "#75688B",
        "dot_fill": "#78629E",
        "dot_halo": "#78629E",
        "title_primary": "#665181",
        "title_sep": "#A08FB8",
        "title_accent": "#78629E",
        "subtitle": "#5A6274",
        "purple": "#78629E",
        "purple_deep": "#665181",
        "blue": "#5E83A0",
        "blue_soft": "#6D8FA8",
        "grid": "#DFD7EB",
        "grid_opacity": "0.62",
        "glow_purple": "#BCA6E6",
        "glow_purple_opacity": "0.18",
        "glow_blue": "#8CB8D6",
        "glow_blue_opacity": "0.18",
        "orbit_primary": "#B9A7D1",
        "orbit_outer_dash": "#C8BADD",
        "orbit_inner_ref": "#D2C6E2",
        "orbit_secondary": "#A9C5D9",
        "orbit_secondary_inner": "#C2D6E4",
        "tick_major": "#9D8AB8",
        "tick_minor": "#CFC4DF",
        "orbit_tick_major": "#78629E",
        "orbit_tick_major_opacity": "0.78",
        "orbit_tick_minor": "#78629E",
        "orbit_tick_minor_opacity": "0.40",
        "crosshair": "#BFAFD6",
        "bracket": "#B6A5CE",
        "node_surface": "#FFFDFC",
        "curve_3_opacity": "0.48",
    },
    "dark": {
        "filename": "assets/header-dark.svg",
        "title": "liuyuxin · Quetzal",
        "desc": (
            "NWPU Software Engineering. Building useful software, one detail at a time. "
            "Dark theme architectural precision header."
        ),
        "bg_start": "#191D2B",
        "bg_mid": "#141824",
        "bg_end": "#121A28",
        "border": "#2C3348",
        "top_highlight": "#495375",
        "top_highlight_opacity": "0.38",
        "eyebrow": "#959FB8",
        "dot_fill": "#B79EEB",
        "dot_halo": "#B79EEB",
        "title_primary": "#ECE7F8",
        "title_sep": "#8E80B5",
        "title_accent": "#C6B3F0",
        "subtitle": "#98A2BA",
        "purple": "#B79EEB",
        "purple_deep": "#C6B3F0",
        "blue": "#7CB4DB",
        "blue_soft": "#7CB4DB",
        "grid": "#283047",
        "grid_opacity": "0.85",
        "glow_purple": "#9A7EE0",
        "glow_purple_opacity": "0.15",
        "glow_blue": "#5FA4D4",
        "glow_blue_opacity": "0.14",
        "orbit_primary": "#665B8F",
        "orbit_outer_dash": "#4B456B",
        "orbit_inner_ref": "#3D3A59",
        "orbit_secondary": "#4E7899",
        "orbit_secondary_inner": "#395872",
        "tick_major": "#7D6FA8",
        "tick_minor": "#454D6B",
        "orbit_tick_major": "#7D6FA8",
        "orbit_tick_major_opacity": "",
        "orbit_tick_minor": "#454D6B",
        "orbit_tick_minor_opacity": "",
        "crosshair": "#4D5778",
        "bracket": "#596387",
        "node_surface": "#141824",
        "curve_3_opacity": "0.45",
    },
}


def fmt(value: float) -> str:
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def escaped(value: object) -> str:
    return html.escape(str(value), quote=True)


def polar(cx: float, cy: float, radius: float, deg: float) -> tuple[float, float]:
    rad = math.radians(deg)
    return cx + radius * math.cos(rad), cy + radius * math.sin(rad)


def arc_path(cx: float, cy: float, radius: float, start_deg: float, end_deg: float) -> str:
    x1, y1 = polar(cx, cy, radius, start_deg)
    x2, y2 = polar(cx, cy, radius, end_deg)
    sweep = (end_deg - start_deg) % 360.0
    large_arc = 1 if sweep > 180.0 else 0
    return f"M{fmt(x1)} {fmt(y1)} A{fmt(radius)} {fmt(radius)} 0 {large_arc} 1 {fmt(x2)} {fmt(y2)}"


def circle_intersections(
    cx1: float, cy1: float, r1: float, cx2: float, cy2: float, r2: float
) -> tuple[tuple[float, float], tuple[float, float]]:
    dx, dy = cx2 - cx1, cy2 - cy1
    dist = math.hypot(dx, dy)
    a = (r1 * r1 - r2 * r2 + dist * dist) / (2.0 * dist)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    mx = cx1 + a * dx / dist
    my = cy1 + a * dy / dist
    rx = -dy * (h / dist)
    ry = dx * (h / dist)
    p1 = (mx + rx, my + ry)
    p2 = (mx - rx, my - ry)
    # Return (upper_point, lower_point) ordered by y ascending.
    return (p1, p2) if p1[1] <= p2[1] else (p2, p1)


def cubic_point(
    p0: tuple[float, float],
    c1: tuple[float, float],
    c2: tuple[float, float],
    p3: tuple[float, float],
    t: float,
) -> tuple[float, float]:
    mt = 1.0 - t
    x = (
        mt**3 * p0[0]
        + 3.0 * mt**2 * t * c1[0]
        + 3.0 * mt * t**2 * c2[0]
        + t**3 * p3[0]
    )
    y = (
        mt**3 * p0[1]
        + 3.0 * mt**2 * t * c1[1]
        + 3.0 * mt * t**2 * c2[1]
        + t**3 * p3[1]
    )
    return x, y


def find_curve_circle_t(
    p0: tuple[float, float],
    c1: tuple[float, float],
    c2: tuple[float, float],
    p3: tuple[float, float],
    cx: float,
    cy: float,
    radius: float,
    t_low: float,
    t_high: float,
) -> float:
    """Bisect to find the exact parameter t where the cubic curve crosses the circle."""
    def signed_dist(t: float) -> float:
        x, y = cubic_point(p0, c1, c2, p3, t)
        return math.hypot(x - cx, y - cy) - radius

    f_low = signed_dist(t_low)
    for _ in range(48):
        mid = 0.5 * (t_low + t_high)
        f_mid = signed_dist(mid)
        if (f_low <= 0) == (f_mid <= 0):
            t_low, f_low = mid, f_mid
        else:
            t_high = mid
    return 0.5 * (t_low + t_high)


def cubic_svg(
    p0: tuple[float, float],
    c1: tuple[float, float],
    c2: tuple[float, float],
    p3: tuple[float, float],
) -> str:
    return (
        f"M{fmt(p0[0])} {fmt(p0[1])} "
        f"C{fmt(c1[0])} {fmt(c1[1])} {fmt(c2[0])} {fmt(c2[1])} {fmt(p3[0])} {fmt(p3[1])}"
    )


def build_grid(palette: dict[str, str]) -> list[str]:
    lines: list[str] = ['  <g mask="url(#grid-fade)">']
    # Architectural orthogonal micro-grid on the right half only (x: 500..812, y: 16..144).
    step = 24
    v_parts = [f"M{x} 12V148" for x in range(512, 812, step)]
    h_parts = [f"M500 {y}H812" for y in range(20, 148, step)]
    lines.append(
        f'    <path d="{" ".join(v_parts + h_parts)}" fill="none" '
        f'stroke="{palette["grid"]}" stroke-width="0.65" stroke-opacity="{palette["grid_opacity"]}" />'
    )
    # Fine coordinate dots and micro-crosses at alternating intersections.
    cross_parts: list[str] = []
    dot_nodes: list[str] = []
    for ix, x in enumerate(range(512, 812, step)):
        for iy, y in enumerate(range(20, 148, step)):
            if (ix + iy) % 2 == 0:
                cross_parts.append(f"M{x - 2.5:g} {y:g}H{x + 2.5:g} M{x:g} {y - 2.5:g}V{y + 2.5:g}")
            else:
                dot_nodes.append(
                    f'    <circle cx="{x}" cy="{y}" r="0.95" fill="{palette["grid"]}" '
                    f'fill-opacity="{palette["grid_opacity"]}" />'
                )
    lines.append(
        f'    <path d="{" ".join(cross_parts)}" fill="none" '
        f'stroke="{palette["tick_minor"]}" stroke-width="0.7" stroke-opacity="0.75" />'
    )
    lines.extend(dot_nodes)
    lines.append("  </g>")
    return lines


def build_emblem(palette: dict[str, str]) -> list[str]:
    cx1, cy1, r1 = 692.0, 80.0, 56.0
    cx2, cy2, r2 = 726.0, 96.0, 32.0

    lines: list[str] = ['  <g clip-path="url(#emblem-clip)">']

    # 1. Outer dashed helper orbit arcs (r=64).
    r_outer = 64.0
    helper_arcs = [
        arc_path(cx1, cy1, r_outer, -152.0, -56.0),
        arc_path(cx1, cy1, r_outer, 16.0, 118.0),
        arc_path(cx1, cy1, r_outer, 154.0, 196.0),
    ]
    lines.append(
        f'    <path d="{" ".join(helper_arcs)}" fill="none" stroke="{palette["orbit_outer_dash"]}" '
        f'stroke-width="0.95" stroke-dasharray="3 4" stroke-linecap="round" />'
    )

    # 2. Primary orbit ring (r=56), inner dashed reference ring (r=42), and luminous arc highlight.
    lines.append(
        f'    <circle cx="{fmt(cx1)}" cy="{fmt(cy1)}" r="{fmt(r1)}" fill="none" '
        f'stroke="{palette["orbit_primary"]}" stroke-width="1.15" />'
    )
    lines.append(
        f'    <circle cx="{fmt(cx1)}" cy="{fmt(cy1)}" r="42" fill="none" '
        f'stroke="{palette["orbit_inner_ref"]}" stroke-width="0.75" stroke-dasharray="1.5 4" />'
    )
    lines.append(
        f'    <path d="{arc_path(cx1, cy1, r1, -148.0, -18.0)}" fill="none" '
        f'stroke="url(#orbit-grad-main)" stroke-width="1.9" stroke-linecap="round" />'
    )

    # 3. 24 mathematically calculated radial angle ticks (every 30 deg major, odd 15 deg minor).
    major_ticks: list[str] = []
    minor_ticks: list[str] = []
    for idx in range(24):
        deg = idx * 15.0
        if idx % 2 == 0:
            x_in, y_in = polar(cx1, cy1, 51.5, deg)
            x_out, y_out = polar(cx1, cy1, 59.5, deg)
            major_ticks.append(f"M{fmt(x_in)} {fmt(y_in)}L{fmt(x_out)} {fmt(y_out)}")
        else:
            x_in, y_in = polar(cx1, cy1, 53.5, deg)
            x_out, y_out = polar(cx1, cy1, 57.5, deg)
            minor_ticks.append(f"M{fmt(x_in)} {fmt(y_in)}L{fmt(x_out)} {fmt(y_out)}")
    minor_opacity_attr = (
        f' stroke-opacity="{palette["orbit_tick_minor_opacity"]}"'
        if palette["orbit_tick_minor_opacity"]
        else ""
    )
    major_opacity_attr = (
        f' stroke-opacity="{palette["orbit_tick_major_opacity"]}"'
        if palette["orbit_tick_major_opacity"]
        else ""
    )
    lines.append(
        f'    <path d="{" ".join(minor_ticks)}" fill="none" '
        f'stroke="{palette["orbit_tick_minor"]}" stroke-width="0.8"{minor_opacity_attr} stroke-linecap="round" />'
    )
    lines.append(
        f'    <path d="{" ".join(major_ticks)}" fill="none" '
        f'stroke="{palette["orbit_tick_major"]}" stroke-width="1.15"{major_opacity_attr} stroke-linecap="round" />'
    )

    # 4. 4-way precision crosshair reticle on primary center + cardinal outer pointers.
    reticle_parts: list[str] = []
    for deg in (0.0, 90.0, 180.0, 270.0):
        xi1, yi1 = polar(cx1, cy1, 8.5, deg)
        xi2, yi2 = polar(cx1, cy1, 17.5, deg)
        xo1, yo1 = polar(cx1, cy1, 61.5, deg)
        xo2, yo2 = polar(cx1, cy1, 66.5, deg)
        reticle_parts.append(f"M{fmt(xi1)} {fmt(yi1)}L{fmt(xi2)} {fmt(yi2)}")
        reticle_parts.append(f"M{fmt(xo1)} {fmt(yo1)}L{fmt(xo2)} {fmt(yo2)}")
    lines.append(
        f'    <path d="{" ".join(reticle_parts)}" fill="none" '
        f'stroke="{palette["crosshair"]}" stroke-width="0.85" stroke-linecap="round" />'
    )
    lines.append(
        f'    <circle cx="{fmt(cx1)}" cy="{fmt(cy1)}" r="4.5" fill="none" '
        f'stroke="{palette["tick_major"]}" stroke-width="0.85" />'
    )
    lines.append(
        f'    <circle cx="{fmt(cx1)}" cy="{fmt(cy1)}" r="1.6" fill="{palette["purple"]}" />'
    )

    # 5. Eccentric secondary orbit (cx=726, cy=96, r=32) with highlight arc and inner dashed ring.
    lines.append(
        f'    <circle cx="{fmt(cx2)}" cy="{fmt(cy2)}" r="{fmt(r2)}" fill="none" '
        f'stroke="{palette["orbit_secondary"]}" stroke-width="1.15" />'
    )
    lines.append(
        f'    <path d="{arc_path(cx2, cy2, r2, -32.0, 124.0)}" fill="none" '
        f'stroke="url(#orbit-grad-sub)" stroke-width="1.85" stroke-linecap="round" />'
    )
    lines.append(
        f'    <circle cx="{fmt(cx2)}" cy="{fmt(cy2)}" r="23.5" fill="none" '
        f'stroke="{palette["orbit_secondary_inner"]}" stroke-width="0.85" stroke-dasharray="2.5 3.5" />'
    )
    sub_cross = [
        f"M{fmt(cx2 - 7)} {fmt(cy2)}H{fmt(cx2 - 3.5)}",
        f"M{fmt(cx2 + 3.5)} {fmt(cy2)}H{fmt(cx2 + 7)}",
        f"M{fmt(cx2)} {fmt(cy2 - 7)}V{fmt(cy2 - 3.5)}",
        f"M{fmt(cx2)} {fmt(cy2 + 3.5)}V{fmt(cy2 + 7)}",
    ]
    lines.append(
        f'    <path d="{" ".join(sub_cross)}" fill="none" '
        f'stroke="{palette["orbit_secondary"]}" stroke-width="0.75" stroke-linecap="round" />'
    )
    lines.append(
        f'    <circle cx="{fmt(cx2)}" cy="{fmt(cy2)}" r="1.8" fill="{palette["blue"]}" />'
    )

    # 6. Three smooth intertwined cubic Bezier tracking arcs (widths 1.8 / 1.15 / 0.7).
    c1_pts = ((554.0, 122.0), (618.0, 128.0), (652.0, 34.0), (788.0, 36.0))
    c2_pts = ((560.0, 134.0), (636.0, 132.0), (692.0, 62.0), (792.0, 56.0))
    c3_pts = ((562.0, 108.0), (616.0, 108.0), (648.0, 22.0), (776.0, 24.0))

    lines.append(
        f'    <path d="{cubic_svg(*c3_pts)}" fill="none" stroke="url(#trace-grad)" '
        f'stroke-width="0.7" stroke-opacity="{palette["curve_3_opacity"]}" stroke-linecap="round" />'
    )
    lines.append(
        f'    <path d="{cubic_svg(*c2_pts)}" fill="none" stroke="url(#trace-grad-rev)" '
        f'stroke-width="1.15" stroke-opacity="0.78" stroke-linecap="round" />'
    )
    lines.append(
        f'    <path d="{cubic_svg(*c1_pts)}" fill="none" stroke="url(#trace-grad)" '
        f'stroke-width="1.8" stroke-linecap="round" />'
    )

    # 7. Two minimal geometric L-shaped engineering corner brackets with micro-ruler ticks.
    # Top-left corner bracket at (552, 17) and bottom-right at (796, 143).
    brackets = [
        # Top-left L-bracket + 3 precision ruler ticks
        "M552 28V17H566",
        "M572 17V20.5 M578 17V19.5 M584 17V20.5",
        # Bottom-right L-bracket + 3 precision ruler ticks
        "M796 132V143H782",
        "M776 143V139.5 M770 143V140.5 M764 143V139.5",
    ]
    lines.append(
        f'    <path d="{" ".join(brackets)}" fill="none" '
        f'stroke="{palette["bracket"]}" stroke-width="1.0" stroke-linecap="round" stroke-linejoin="round" />'
    )

    # 8. Five concentric precision telemetry nodes on true intersections & curve anchors.
    int_top, int_bot = circle_intersections(cx1, cy1, r1, cx2, cy2, r2)
    t_cross = find_curve_circle_t(*c1_pts, cx1, cy1, r1, 0.25, 0.55)
    p_cross = cubic_point(*c1_pts, t_cross)
    p_entry = cubic_point(*c1_pts, 0.19)
    p_term = cubic_point(*c1_pts, 0.94)

    nodes = [
        # (point, color_key, halo_r, ring_r, core_r)
        (p_entry, "blue", 7.2, 4.0, 1.9),
        (p_cross, "purple", 8.2, 4.5, 2.2),
        (int_bot, "purple", 7.4, 4.1, 2.0),
        (int_top, "blue", 8.4, 4.6, 2.2),
        (p_term, "purple", 8.0, 4.4, 2.1),
    ]
    for (nx, ny), color_key, halo_r, ring_r, core_r in nodes:
        color = palette[color_key]
        lines.append(
            f'    <circle cx="{fmt(nx)}" cy="{fmt(ny)}" r="{fmt(halo_r)}" '
            f'fill="{color}" fill-opacity="0.18" />'
        )
        lines.append(
            f'    <circle cx="{fmt(nx)}" cy="{fmt(ny)}" r="{fmt(ring_r)}" '
            f'fill="{palette["node_surface"]}" stroke="{color}" stroke-width="1.35" />'
        )
        lines.append(
            f'    <circle cx="{fmt(nx)}" cy="{fmt(ny)}" r="{fmt(core_r)}" '
            f'fill="{color}" />'
        )

    lines.append("  </g>")
    return lines


def render_header(theme: str) -> str:
    p = PALETTES[theme]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title description">',
        f'  <title id="title">{escaped(p["title"])}</title>',
        f'  <desc id="description">{escaped(p["desc"])}</desc>',
        "  <defs>",
        '    <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">',
        f'      <stop offset="0%" stop-color="{p["bg_start"]}" />',
        f'      <stop offset="52%" stop-color="{p["bg_mid"]}" />',
        f'      <stop offset="100%" stop-color="{p["bg_end"]}" />',
        "    </linearGradient>",
        '    <linearGradient id="accent-bar" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'      <stop offset="0%" stop-color="{p["purple"]}" />',
        f'      <stop offset="100%" stop-color="{p["blue"]}" />',
        "    </linearGradient>",
        '    <linearGradient id="orbit-grad-main" x1="0%" y1="0%" x2="100%" y2="100%">',
        f'      <stop offset="0%" stop-color="{p["purple"]}" />',
        f'      <stop offset="100%" stop-color="{p["blue"]}" />',
        "    </linearGradient>",
        '    <linearGradient id="orbit-grad-sub" x1="0%" y1="100%" x2="100%" y2="0%">',
        f'      <stop offset="0%" stop-color="{p["blue"]}" />',
        f'      <stop offset="100%" stop-color="{p["purple"]}" />',
        "    </linearGradient>",
        '    <linearGradient id="trace-grad" x1="0%" y1="100%" x2="100%" y2="0%">',
        f'      <stop offset="0%" stop-color="{p["purple"]}" />',
        f'      <stop offset="100%" stop-color="{p["blue"]}" />',
        "    </linearGradient>",
        '    <linearGradient id="trace-grad-rev" x1="0%" y1="100%" x2="100%" y2="0%">',
        f'      <stop offset="0%" stop-color="{p["blue"]}" />',
        f'      <stop offset="100%" stop-color="{p["purple"]}" />',
        "    </linearGradient>",
        '    <radialGradient id="glow-purple" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{p["glow_purple"]}" stop-opacity="{p["glow_purple_opacity"]}" />',
        f'      <stop offset="100%" stop-color="{p["glow_purple"]}" stop-opacity="0" />',
        "    </radialGradient>",
        '    <radialGradient id="glow-blue" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{p["glow_blue"]}" stop-opacity="{p["glow_blue_opacity"]}" />',
        f'      <stop offset="100%" stop-color="{p["glow_blue"]}" stop-opacity="0" />',
        "    </radialGradient>",
        '    <linearGradient id="grid-fade-grad" x1="500" y1="0" x2="816" y2="0" gradientUnits="userSpaceOnUse">',
        '      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0" />',
        '      <stop offset="34%" stop-color="#FFFFFF" stop-opacity="0.9" />',
        '      <stop offset="88%" stop-color="#FFFFFF" stop-opacity="0.85" />',
        '      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.25" />',
        "    </linearGradient>",
        '    <mask id="grid-fade">',
        '      <rect x="500" y="0" width="320" height="160" fill="url(#grid-fade-grad)" />',
        "    </mask>",
        '    <clipPath id="card-clip">',
        '      <rect x="1" y="1" width="818" height="158" rx="17.5" />',
        "    </clipPath>",
        '    <clipPath id="emblem-clip">',
        '      <rect x="545" y="10" width="257" height="140" rx="10" />',
        "    </clipPath>",
        "  </defs>",
        # Card surface and crisp 1px border
        f'  <rect x="0.5" y="0.5" width="819" height="159" rx="18" fill="url(#bg-grad)" stroke="{p["border"]}" />',
        # Clipped interior decorations
        '  <g clip-path="url(#card-clip)">',
        # Top-edge 1px subtle highlight
        f'    <line x1="18" y1="1.5" x2="802" y2="1.5" stroke="{p["top_highlight"]}" '
        f'stroke-width="1" stroke-opacity="{p["top_highlight_opacity"]}" />',
        # Soft ambient radial glows (right side only)
        '    <circle cx="672" cy="54" r="118" fill="url(#glow-purple)" />',
        '    <circle cx="748" cy="112" r="112" fill="url(#glow-blue)" />',
    ]
    parts.extend(build_grid(p))
    parts.extend(build_emblem(p))
    parts.append("  </g>")

    # Left typography block (x=34, >= 70px clearance from emblem at x=545)
    parts.extend([
        f'  <g font-family="{escaped(FONT)}">',
        # Eyebrow micro-label with dual-layer concentric breathing dot (y=38)
        f'    <circle cx="39" cy="34" r="5" fill="{p["dot_halo"]}" fill-opacity="0.2" />',
        f'    <circle cx="39" cy="34" r="2.3" fill="{p["dot_fill"]}" />',
        f'    <text x="51" y="38" font-size="11.5" font-weight="600" letter-spacing="1.6" '
        f'fill="{p["eyebrow"]}">NWPU · SOFTWARE ENGINEERING</text>',
        # Primary title (y=82)
        f'    <text x="34" y="82" font-size="34" font-weight="650" letter-spacing="-0.3" '
        f'fill="{p["title_primary"]}">liuyuxin '
        f'<tspan fill="{p["title_sep"]}" font-weight="400">·</tspan> '
        f'<tspan fill="{p["title_accent"]}">Quetzal</tspan></text>',
        # Subtitle (y=114)
        f'    <text x="34" y="114" font-size="17" font-weight="400" '
        f'fill="{p["subtitle"]}">Building useful software, one detail at a time.</text>',
        # Bottom accent bar
        '    <rect x="34" y="132" width="54" height="3" rx="1.5" fill="url(#accent-bar)" />',
        "  </g>",
        "</svg>\n",
    ])
    return "\n".join(parts)


def write_if_changed(path: Path, content: bytes) -> bool:
    previous = path.read_bytes() if path.exists() else None
    if previous == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as handle:
        staged = Path(handle.name)
        handle.write(content)
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(staged, 0o644)
    os.replace(staged, path)
    return True


def main() -> int:
    changed = 0
    for theme, palette in PALETTES.items():
        target = ROOT / palette["filename"]
        svg_bytes = render_header(theme).encode("utf-8")
        if write_if_changed(target, svg_bytes):
            changed += 1
    print(f"Rendered 2 header SVGs (light & dark); {changed} file(s) changed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
