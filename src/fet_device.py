"""Device models for the three N-channel FET families in Lab 06.

Unit system: currents in mA, voltages in V, resistances in kOhm,
and K in mA/V^2 (mA * kOhm = V).
"""

from __future__ import annotations

DEVICES = ("jfet", "dmos", "emos")


def _check_device(device: str) -> None:
    if device not in DEVICES:
        raise ValueError(f"ไม่รู้จักชนิด FET: {device}")


def threshold_v(device: str, params: dict) -> float:
    """Return the pinch-off / threshold voltage that shapes the parabola."""
    _check_device(device)
    if device in ("jfet", "dmos"):
        return float(params["vp_v"])
    return float(params["vt_v"])


def device_id(device: str, params: dict, vgs_v: float) -> float:
    """Return drain current in mA at the given VGS for the selected device.

    JFET: Shockley on VP <= VGS <= 0; below VP is cutoff (0 mA);
          VGS > 0 is outside the Lab 06 JFET model and raises ValueError.
    d-MOSFET: Shockley on VGS >= VP, including positive VGS;
              below VP is cutoff.
    e-MOSFET: square law K * (VGS - VT)^2 for VGS > VT; at or below VT
              is cutoff.
    """
    _check_device(device)
    if device == "jfet":
        vp = float(params["vp_v"])
        idss = float(params["idss_ma"])
        if vgs_v > 0.0:
            raise ValueError("JFET N-channel รับ VGS บวกไม่ได้ (นอกขอบเขตแบบจำลอง)")
        if vgs_v < vp:
            return 0.0
        return idss * (1.0 - vgs_v / vp) ** 2
    if device == "dmos":
        vp = float(params["vp_v"])
        idss = float(params["idss_ma"])
        if vgs_v < vp:
            return 0.0
        return idss * (1.0 - vgs_v / vp) ** 2
    vt = float(params["vt_v"])
    k = float(params["k_ma_per_v2"])
    if vgs_v <= vt:
        return 0.0
    return k * (vgs_v - vt) ** 2


def is_conducting(device: str, params: dict, vgs_v: float) -> bool:
    """Return True when the device is in its conducting domain (ID > 0)."""
    _check_device(device)
    vth = threshold_v(device, params)
    if device == "jfet":
        return vth < vgs_v <= 0.0
    return vgs_v > vth


def transfer_curve(
    device: str,
    params: dict,
    vgs_min: float,
    vgs_max: float,
    n: int = 121,
) -> list[tuple[float, float]]:
    """Return n evenly spaced (vgs_v, id_ma) samples over [vgs_min, vgs_max]."""
    _check_device(device)
    if n < 2:
        raise ValueError("จำนวนจุดต้องมีอย่างน้อย 2 จุด")
    if vgs_max <= vgs_min:
        raise ValueError("ช่วง VGS ต้องมีค่าสูงสุดมากกว่าค่าต่ำสุด")
    step = (vgs_max - vgs_min) / (n - 1)
    points: list[tuple[float, float]] = []
    for i in range(n):
        vgs = vgs_min + i * step
        if i == n - 1:
            vgs = vgs_max
        points.append((vgs, device_id(device, params, vgs)))
    return points
