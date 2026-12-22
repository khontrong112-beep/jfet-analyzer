"""Bias solver for N-channel FET circuits (EE01-EE09).

Unit system: currents in mA, voltages in V, resistances in kOhm.
"""

from __future__ import annotations

import math

from src.fet_device import device_id, is_conducting, threshold_v

_SUPPORTED = {
    ("jfet", "fixed"),
    ("jfet", "self"),
    ("jfet", "divider"),
    ("dmos", "fixed"),
    ("dmos", "self"),
    ("dmos", "divider"),
    ("emos", "fixed"),
    ("emos", "divider"),
    ("emos", "feedback"),
}


def _fmt(value: float) -> str:
    """Format to 3 decimals without printing -0.000."""
    return f"{round(value, 3) + 0.0:.3f}"


def _device_params(device: str, p: dict) -> dict:
    if device in ("jfet", "dmos"):
        return {"idss_ma": p["idss_ma"], "vp_v": p["vp_v"]}
    return {"vt_v": p["vt_v"], "k_ma_per_v2": p["k_ma_per_v2"]}


def _divider_vg(p: dict) -> float:
    return p["vdd_v"] * p["r2_kohm"] / (p["r1_kohm"] + p["r2_kohm"])


def _threshold_name(device: str) -> str:
    return "VT" if device == "emos" else "VP"


def _device_equation(device: str, p: dict, vgs_v: float, id_ma: float) -> str:
    if device in ("jfet", "dmos"):
        return (
            f"ID = IDSS(1 − VGS/VP)² = {_fmt(p['idss_ma'])}(1 − ({_fmt(vgs_v)})/"
            f"({_fmt(p['vp_v'])}))² = {_fmt(id_ma)} mA"
        )
    return (
        f"ID = K(VGS − VT)² = {_fmt(p['k_ma_per_v2'])}({_fmt(vgs_v)} − "
        f"{_fmt(p['vt_v'])})² = {_fmt(id_ma)} mA"
    )


def _build_equations(
    device: str,
    bias: str,
    p: dict,
    vgs_v: float,
    id_ma: float,
    vg_v: float,
    vs_v: float,
    vd_v: float,
    vds_v: float,
    cutoff: bool = False,
) -> list[str]:
    lines: list[str] = []
    vth = threshold_v(device, _device_params(device, p))

    if bias == "fixed":
        lines.append(f"VGS = VG = {_fmt(vgs_v)} V")
    elif bias == "self":
        rs = p.get("rs_kohm", 1.0)
        lines.append(
            f"VGS = −ID·RS = −{_fmt(id_ma)}×{_fmt(rs)} = {_fmt(vgs_v)} V"
        )
    elif bias == "divider":
        vg = _divider_vg(p)
        lines.append(
            f"VG = VDD·R2/(R1+R2) = {_fmt(p['vdd_v'])}×{_fmt(p['r2_kohm'])}/"
            f"({_fmt(p['r1_kohm'])}+{_fmt(p['r2_kohm'])}) = {_fmt(vg)} V"
        )
        if cutoff:
            lines.append(f"VGS = VG = {_fmt(vgs_v)} V (ID = 0)")
        else:
            lines.append(
                f"VGS = VG − ID·RS = {_fmt(vg)} − {_fmt(id_ma)}×"
                f"{_fmt(p['rs_kohm'])} = {_fmt(vgs_v)} V"
            )
    elif bias == "feedback":
        if cutoff:
            lines.append(f"VGS = VD = VDD = {_fmt(vgs_v)} V (ID = 0)")
        else:
            lines.append(
                f"VGS = VD = VDD − ID·RD = {_fmt(p['vdd_v'])} − "
                f"{_fmt(id_ma)}×{_fmt(p['rd_kohm'])} = {_fmt(vgs_v)} V"
            )

    if cutoff:
        lines.append(
            f"VGS = {_fmt(vgs_v)} V ≤ {_threshold_name(device)} = {_fmt(vth)} V"
            " → ID = 0.000 mA (Cutoff)"
        )
    else:
        lines.append(_device_equation(device, p, vgs_v, id_ma))

    rs = p.get("rs_kohm", 0.0) if bias in ("self", "divider") else 0.0
    if bias in ("self", "divider"):
        lines.append(f"VS = ID·RS = {_fmt(id_ma)}×{_fmt(rs)} = {_fmt(vs_v)} V")
    else:
        lines.append(f"VS = {_fmt(vs_v)} V (source grounded)")
    lines.append(f"VG = VGS + VS = {_fmt(vgs_v)} + {_fmt(vs_v)} = {_fmt(vg_v)} V")
    lines.append(
        f"VD = VDD − ID·RD = {_fmt(p['vdd_v'])} − {_fmt(id_ma)}×"
        f"{_fmt(p['rd_kohm'])} = {_fmt(vd_v)} V"
    )
    lines.append(f"VDS = VD − VS = {_fmt(vd_v)} − {_fmt(vs_v)} = {_fmt(vds_v)} V")
    return lines


def _node_voltages(id_ma: float, rs_kohm: float, vdd_v: float, rd_kohm: float, vgs_v: float):
    vs_v = id_ma * rs_kohm
    vg_v = vgs_v + vs_v
    vd_v = vdd_v - id_ma * rd_kohm
    vds_v = vd_v - vs_v
    return vg_v, vs_v, vd_v, vds_v


def _cutoff_result(device: str, bias: str, p: dict, vgsq_v: float, rs_kohm: float) -> dict:
    vdd = p["vdd_v"]
    rd = p["rd_kohm"]
    vg, vs, vd, vds = _node_voltages(0.0, rs_kohm, vdd, rd, vgsq_v)
    vth = threshold_v(device, _device_params(device, p))
    warning = (
        f"UNRELIABLE — อุปกรณ์อยู่ใน Cutoff: VGSQ = {_fmt(vgsq_v)} V ≤ {_threshold_name(device)} = "
        f"{_fmt(vth)} V, IDQ = 0.000 mA — ไม่ใช่ Q-point ที่ใช้งานได้ตามแบบจำลอง"
    )
    return {
        "device": device,
        "bias": bias,
        "idq_ma": 0.0,
        "vgsq_v": vgsq_v,
        "vdsq_v": vds,
        "vg_v": vg,
        "vs_v": vs,
        "vd_v": vd,
        "status": "Cutoff",
        "warning": warning,
        "equations": _build_equations(
            device, bias, p, vgsq_v, 0.0, vg, vs, vd, vds, cutoff=True
        ),
    }


def _conducting_result(
    device: str,
    bias: str,
    p: dict,
    vgsq_v: float,
    idq_ma: float,
    rs_kohm: float,
) -> dict:
    vdd = p["vdd_v"]
    rd = p["rd_kohm"]
    vg, vs, vd, vds = _node_voltages(idq_ma, rs_kohm, vdd, rd, vgsq_v)
    vth = threshold_v(device, _device_params(device, p))
    overdrive = vgsq_v - vth
    if vds >= overdrive - 1e-12:
        status = "Saturation"
        warning = None
    else:
        status = "Model not applicable"
        warning = (
            f"UNRELIABLE — VDSQ = {_fmt(vds)} V < VGSQ − {_threshold_name(device)} = "
            f"{_fmt(overdrive)} V; แบบจำลองไม่ครอบคลุมกรณีนี้ (ไม่ใช่ Saturation)"
        )
    return {
        "device": device,
        "bias": bias,
        "idq_ma": idq_ma,
        "vgsq_v": vgsq_v,
        "vdsq_v": vds,
        "vg_v": vg,
        "vs_v": vs,
        "vd_v": vd,
        "status": status,
        "warning": warning,
        "equations": _build_equations(
            device, bias, p, vgsq_v, idq_ma, vg, vs, vd, vds
        ),
    }


def _no_root_result(device: str, bias: str) -> dict:
    return {
        "device": device,
        "bias": bias,
        "idq_ma": None,
        "vgsq_v": None,
        "vdsq_v": None,
        "vg_v": None,
        "vs_v": None,
        "vd_v": None,
        "status": "No physical root",
        "warning": (
            "ไม่พบคำตอบทางกายภาพ: เส้น Bias Line ไม่ตัดกับกราฟ Transfer ในช่วงที่อุปกรณ์นำกระแส "
            "และเงื่อนไข Cutoff ก็ไม่สอดคล้องกับวงจร"
        ),
        "equations": [],
    }


def _solve_quadratic(a: float, b: float, c: float) -> list[float]:
    disc = b * b - 4.0 * a * c
    tol = 1e-12 * max(abs(b * b), abs(4.0 * a * c), 1.0)
    if disc < -tol:
        return []
    if disc < 0.0:
        disc = 0.0
    root = math.sqrt(disc)
    if root == 0.0:
        return [-b / (2.0 * a)]
    return [(-b - root) / (2.0 * a), (-b + root) / (2.0 * a)]


def solve_q_point(device: str, bias: str, p: dict) -> dict:
    """Solve the DC Q-point for one of the nine supported (device, bias) pairs."""
    if (device, bias) not in _SUPPORTED:
        raise ValueError(f"ไม่รองรับชนิด FET '{device}' กับวงจร '{bias}'")

    dparams = _device_params(device, p)
    vdd = p["vdd_v"]
    rd = p["rd_kohm"]
    rs = p.get("rs_kohm", 0.0) if bias in ("self", "divider") else 0.0

    if bias == "fixed":
        vgsq = p["vg_v"]
        idq = device_id(device, dparams, vgsq)
        if idq <= 0.0:
            return _cutoff_result(device, bias, p, vgsq, rs)
        return _conducting_result(device, bias, p, vgsq, idq, rs)

    if bias == "self":
        m = -1.0 / rs
        q_line = 0.0
        vgs_off = 0.0
    elif bias == "divider":
        vg = _divider_vg(p)
        m = -1.0 / rs
        q_line = vg / rs
        vgs_off = vg
    else:  # feedback
        m = -1.0 / rd
        q_line = vdd / rd
        vgs_off = vdd

    vth = threshold_v(device, dparams)
    if device in ("jfet", "dmos"):
        a = p["idss_ma"] / (p["vp_v"] ** 2)
    else:
        a = p["k_ma_per_v2"]

    # a(VGS - vth)^2 = m*VGS + q_line
    coeff_a = a
    coeff_b = -(2.0 * a * vth + m)
    coeff_c = a * vth * vth - q_line
    roots = _solve_quadratic(coeff_a, coeff_b, coeff_c)

    candidates: list[tuple[float, float]] = []
    for vgs in roots:
        if not is_conducting(device, dparams, vgs):
            continue
        id_device = device_id(device, dparams, vgs)
        id_line = m * vgs + q_line
        if id_device <= 1e-12 or id_line <= 1e-12:
            continue
        tolerance = 1e-6 * max(1.0, abs(id_device))
        if abs(id_device - id_line) > tolerance:
            continue
        candidates.append((abs(id_device - id_line), vgs))

    if candidates:
        candidates.sort()
        _, vgsq = candidates[0]
        idq = m * vgsq + q_line
        return _conducting_result(device, bias, p, vgsq, idq, rs)

    if vgs_off <= vth + 1e-12:
        return _cutoff_result(device, bias, p, vgs_off, rs)

    return _no_root_result(device, bias)
