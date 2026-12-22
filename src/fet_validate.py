"""Validate Lab 06 web form inputs and return a solver parameter dict.

Unit system: V, kOhm, mA, and K in mA/V^2. Error messages are in Thai.
"""

from __future__ import annotations

import math

from src.validate import ValidationError

DEVICES = ("jfet", "dmos", "emos")
BIASES_BY_DEVICE = {
    "jfet": ("fixed", "self", "divider"),
    "dmos": ("fixed", "self", "divider"),
    "emos": ("fixed", "divider", "feedback"),
}
DEFAULT_BIAS = {"jfet": "self", "dmos": "self", "emos": "fixed"}
SUPPORTED_COMBOS = {
    (device, bias)
    for device, biases in BIASES_BY_DEVICE.items()
    for bias in biases
}

_FIELD_ALIASES = {
    "vdd_v": ("vdd_v", "vdd"),
    "rd_kohm": ("rd_kohm", "rd"),
    "rs_kohm": ("rs_kohm", "rs"),
    "vg_v": ("vg_v", "vg"),
    "r1_kohm": ("r1_kohm", "r1"),
    "r2_kohm": ("r2_kohm", "r2"),
    "idss_ma": ("idss_ma", "idss"),
    "vp_v": ("vp_v", "vp"),
    "vt_v": ("vt_v", "vt"),
    "k_ma_per_v2": ("k_ma_per_v2", "k"),
}

_LABELS = {
    "vdd_v": "VDD [V]",
    "rd_kohm": "RD [kΩ]",
    "rs_kohm": "RS [kΩ]",
    "vg_v": "VG [V]",
    "r1_kohm": "R1 [kΩ]",
    "r2_kohm": "R2 [kΩ]",
    "idss_ma": "IDSS [mA]",
    "vp_v": "VP [V]",
    "vt_v": "VT [V]",
    "k_ma_per_v2": "K [mA/V²]",
}


def _read_number(form: dict, key: str) -> float:
    label = _LABELS[key]
    found = False
    raw = None
    for alias in _FIELD_ALIASES[key]:
        if alias in form:
            found = True
            raw = form.get(alias)
            break
    if not found or raw is None or (isinstance(raw, str) and raw.strip() == ""):
        raise ValidationError(f"กรุณากรอกค่า {label}")
    if isinstance(raw, bool):
        raise ValidationError(f"{label} ต้องเป็นตัวเลข")
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} ต้องเป็นตัวเลข (ไม่ใช่ข้อความหรือค่าว่าง)") from None
    if not math.isfinite(value):
        raise ValidationError(f"{label} ต้องเป็นจำนวนจริงที่มีขอบเขต (ไม่ใช่ NaN/Infinity)")
    return value


def parse_case(device: str, bias: str, form: dict) -> dict:
    """Validate one (device, bias) form and return the solver parameter dict."""
    if device not in DEVICES:
        raise ValidationError(f"ไม่รู้จักชนิด FET: {device}")
    if (device, bias) not in SUPPORTED_COMBOS:
        raise ValidationError(f"ไม่รองรับวงจรไบอัส '{bias}' กับ FET ชนิด '{device}'")

    p: dict[str, float] = {}

    vdd = _read_number(form, "vdd_v")
    if vdd <= 0:
        raise ValidationError("VDD ต้องมากกว่า 0 [V]")
    rd = _read_number(form, "rd_kohm")
    if rd <= 0:
        raise ValidationError("RD ต้องมากกว่า 0 [kΩ]")
    p["vdd_v"] = vdd
    p["rd_kohm"] = rd

    if device in ("jfet", "dmos"):
        idss = _read_number(form, "idss_ma")
        if idss <= 0:
            raise ValidationError("IDSS ต้องมากกว่า 0 [mA]")
        vp = _read_number(form, "vp_v")
        if vp >= 0:
            raise ValidationError("VP ต้องติดลบ (N-channel) และต้องไม่เป็นศูนย์ [V]")
        p["idss_ma"] = idss
        p["vp_v"] = vp
    else:
        vt = _read_number(form, "vt_v")
        if vt <= 0:
            raise ValidationError("VT ต้องมากกว่า 0 [V]")
        k = _read_number(form, "k_ma_per_v2")
        if k <= 0:
            raise ValidationError("K ต้องมากกว่า 0 [mA/V²]")
        p["vt_v"] = vt
        p["k_ma_per_v2"] = k

    if bias == "fixed":
        vg = _read_number(form, "vg_v")
        if device == "jfet" and vg > 0:
            raise ValidationError(
                "JFET N-channel รับ VGS บวกไม่ได้: VG ต้องไม่มากกว่า 0 V"
            )
        p["vg_v"] = vg
        p["rs_kohm"] = 0.0
    elif bias == "self":
        rs = _read_number(form, "rs_kohm")
        if rs <= 0:
            raise ValidationError("RS ต้องมากกว่า 0 [kΩ]")
        p["rs_kohm"] = rs
    elif bias == "divider":
        rs = _read_number(form, "rs_kohm")
        if rs <= 0:
            raise ValidationError("RS ต้องมากกว่า 0 [kΩ]")
        r1 = _read_number(form, "r1_kohm")
        if r1 <= 0:
            raise ValidationError("R1 ต้องมากกว่า 0 [kΩ]")
        r2 = _read_number(form, "r2_kohm")
        if r2 <= 0:
            raise ValidationError("R2 ต้องมากกว่า 0 [kΩ]")
        p["rs_kohm"] = rs
        p["r1_kohm"] = r1
        p["r2_kohm"] = r2
    else:  # feedback
        p["rs_kohm"] = 0.0

    return p
