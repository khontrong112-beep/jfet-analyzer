"""Shockley transfer model for an N-channel JFET.

All values use the project unit system: currents in mA, voltages in V,
resistances in kOhm (mA * kOhm = V).
"""


def shockley_id(idss_ma: float, vp_v: float, vgs_v: float) -> float:
    """Return drain current in mA for the given VGS.

    Valid range is vp_v <= vgs_v <= 0.  Below pinch-off the device is in
    cutoff and the current is 0 mA.  Above 0 V is outside the scope of
    this lab and raises ValueError.
    """
    if vgs_v > 0.0:
        raise ValueError("VGS ต้องไม่มากกว่า 0 V (นอกขอบเขตของ Lab 5)")
    if vgs_v < vp_v:
        return 0.0
    return idss_ma * (1.0 - vgs_v / vp_v) ** 2


def curve_points(idss_ma: float, vp_v: float, n: int = 81) -> list[tuple[float, float]]:
    """Return n (vgs_v, id_ma) points evenly spaced from VP to 0 V."""
    if n < 2:
        raise ValueError("จำนวนจุดต้องมีอย่างน้อย 2 จุด")
    step = (0.0 - vp_v) / (n - 1)
    points = []
    for i in range(n):
        vgs = vp_v + i * step
        if i == n - 1:
            vgs = 0.0
        points.append((vgs, shockley_id(idss_ma, vp_v, vgs)))
    return points
