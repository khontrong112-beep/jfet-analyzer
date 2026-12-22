"""Inline SVG schematics for the Lab 06 FET bias circuits."""

from __future__ import annotations

_DEVICE_LABELS = {"jfet": "JFET", "dmos": "d-MOSFET", "emos": "e-MOSFET"}
_SYMBOL_LABELS = {
    "jfet": "N-channel JFET",
    "dmos": "N-channel d-MOSFET",
    "emos": "N-channel e-MOSFET",
}
_BIAS_LABELS = {
    "fixed": "Fixed Bias",
    "self": "Self-Bias",
    "divider": "Voltage-Divider Bias",
    "feedback": "Drain-to-Gate Feedback",
}

_INK = "#17344b"
_WIRE = 2.0


def _fmt(value) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "?"
    return f"{round(number, 3) + 0.0:.3f}"


def _line(x1, y1, x2, y2, width=_WIRE) -> str:
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="{_INK}" stroke-width="{width}" stroke-linecap="round"/>'
    )


def _polyline(points: list[tuple[float, float]], width=_WIRE) -> str:
    pts = " ".join(f"{x},{y}" for x, y in points)
    return (
        f'<polyline points="{pts}" fill="none" stroke="{_INK}" '
        f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def _dot(x, y) -> str:
    return f'<circle cx="{x}" cy="{y}" r="3.2" fill="{_INK}"/>'


def _resistor_v(x, y1, y2, label, side="right") -> str:
    center = (y1 + y2) / 2.0
    top = center - 22.0
    bottom = center + 22.0
    parts = [
        _line(x, y1, x, top),
        _line(x, bottom, x, y2),
        f'<rect x="{x - 9}" y="{top}" width="18" height="44" rx="2" fill="#ffffff" stroke="{_INK}" stroke-width="{_WIRE}"/>',
    ]
    if side == "left":
        tx, anchor = x - 18, "end"
    else:
        tx, anchor = x + 18, "start"
    parts.append(
        f'<text x="{tx}" y="{center + 5}" text-anchor="{anchor}" font-size="13" fill="{_INK}">{label}</text>'
    )
    return "".join(parts)


def _resistor_h(x1, x2, y, label) -> str:
    lo, hi = sorted((x1, x2))
    center = (x1 + x2) / 2.0
    left = center - 22.0
    right = center + 22.0
    parts = [
        _line(x1, y, right if x1 > x2 else left, y),
        _line(left if x1 > x2 else right, y, x2, y),
        f'<rect x="{left}" y="{y - 9}" width="44" height="18" rx="2" fill="#ffffff" stroke="{_INK}" stroke-width="{_WIRE}"/>',
        f'<text x="{center}" y="{y - 16}" text-anchor="middle" font-size="13" fill="{_INK}">{label}</text>',
    ]
    return "".join(parts)


def _ground_symbol(x, y) -> str:
    return (
        _line(x, y, x, y + 8)
        + _line(x - 13, y + 8, x + 13, y + 8)
        + _line(x - 8, y + 14, x + 8, y + 14)
        + _line(x - 4, y + 20, x + 4, y + 20)
    )


def _device_symbol(device: str) -> str:
    parts: list[str] = []
    # Channel at x=390, y=160..220. Gate lead/plate at x=370.
    if device == "emos":
        parts.append(
            f'<line x1="390" y1="160" x2="390" y2="220" stroke="{_INK}" '
            'stroke-width="3" stroke-linecap="round" stroke-dasharray="10 5"/>'
        )
    else:
        parts.append(_line(390, 160, 390, 220, 3.0))

    if device == "jfet":
        parts.append(_line(370, 190, 390, 190, 3.0))
        parts.append(
            f'<polygon points="388,190 376,183 376,197" fill="{_INK}"/>'
        )
    else:
        # Isolated gate plate with a visible gap to the channel.
        parts.append(_line(370, 166, 370, 214, 3.0))
        # N-channel substrate arrow pointing inward, tied down to the source lead.
        parts.append(_line(408, 200, 408, 240))
        parts.append(_line(408, 240, 390, 240))
        parts.append(_polyline([(408, 200), (392, 200)], width=2.2))
        parts.append(f'<polygon points="390,200 401,194 401,206" fill="{_INK}"/>')
        parts.append(_dot(390, 240))

    parts.append(_line(390, 160, 390, 60))  # drain lead
    parts.append(_line(390, 220, 390, 360))  # source lead
    parts.append(
        f'<text x="408" y="254" font-size="13" font-weight="600" fill="{_INK}">'
        f'{_SYMBOL_LABELS[device]}</text>'
    )
    return "".join(p for p in parts if p)


def bias_schematic_svg(device: str, bias: str, p: dict) -> str:
    """Return an inline SVG schematic for one supported (device, bias) circuit."""
    parts: list[str] = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 430" '
        f'width="640" height="430" role="img" '
        f'aria-label="Schematic: {_SYMBOL_LABELS.get(device, device)} {_BIAS_LABELS.get(bias, bias)}" '
        f'data-device="{device}" data-bias="{bias}" class="schematic-svg">'
    )
    parts.append('<rect width="640" height="430" fill="#ffffff"/>')
    parts.append(
        f'<text x="24" y="28" font-size="14" font-weight="700" fill="{_INK}">'
        f'Schematic - {_DEVICE_LABELS.get(device, device)} {_BIAS_LABELS.get(bias, bias)}</text>'
    )
    parts.append(
        f'<g id="device-symbol" data-symbol="{device}">'
        f'{_device_symbol(device)}</g>'
    )

    # Supply and ground rails.
    parts.append(_line(160, 60, 470, 60))
    parts.append(_line(160, 360, 470, 360))
    parts.append(_dot(390, 60))
    parts.append(_dot(390, 360))
    parts.append(_ground_symbol(430, 360))
    parts.append(
        f'<text x="470" y="45" text-anchor="end" font-size="13" fill="{_INK}">'
        f'VDD = {_fmt(p.get("vdd_v"))} V</text>'
    )
    parts.append(
        f'<text x="470" y="392" text-anchor="end" font-size="12" fill="{_INK}">GND</text>'
    )

    # Drain resistor.
    parts.append(_resistor_v(390, 60, 160, f'RD = {_fmt(p.get("rd_kohm"))} kΩ', "right"))

    if bias in ("self", "divider"):
        parts.append(_resistor_v(390, 220, 360, f'RS = {_fmt(p.get("rs_kohm"))} kΩ', "right"))

    if bias == "fixed":
        # Gate is driven by a DC source VG referenced to ground.
        parts.append(_line(370, 190, 278, 190))
        parts.append(
            f'<circle cx="260" cy="190" r="18" fill="#ffffff" stroke="{_INK}" stroke-width="{_WIRE}"/>'
        )
        parts.append(_line(260, 208, 260, 360))
        parts.append(_dot(260, 360))
        parts.append(
            f'<text x="260" y="158" text-anchor="middle" font-size="13" fill="{_INK}">'
            f'VG = {_fmt(p.get("vg_v"))} V</text>'
        )
    elif bias == "self":
        parts.append(_polyline([(370, 190), (160, 190)]))
        parts.append(_resistor_v(160, 190, 360, "RG", "right"))
        parts.append(_dot(160, 360))
    elif bias == "divider":
        parts.append(_resistor_v(160, 60, 190, f'R1 = {_fmt(p.get("r1_kohm"))} kΩ', "left"))
        parts.append(_resistor_v(160, 190, 360, f'R2 = {_fmt(p.get("r2_kohm"))} kΩ', "left"))
        parts.append(_line(160, 190, 370, 190))
        parts.append(_dot(160, 190))
        parts.append(_dot(160, 360))
    elif bias == "feedback":
        parts.append(_dot(390, 145))
        parts.append(_line(390, 145, 320, 145))
        parts.append(_resistor_h(320, 220, 145, "RG (drain-gate feedback)"))
        parts.append(_polyline([(220, 145), (170, 145), (170, 190), (370, 190)]))

    parts.append("</svg>")
    return "".join(parts)
