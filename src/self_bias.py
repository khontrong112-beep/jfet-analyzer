"""Self-bias Q-point solver and operating-region check for an N-channel JFET.

Unit system: currents in mA, voltages in V, resistances in kOhm.
"""

from src.jfet_model import shockley_id


def _self_bias_residual(idss_ma: float, vp_v: float, rs_kohm: float, vgs_v: float) -> float:
    """g(vgs) = Shockley current minus the current demanded by VGS = -ID*RS.

    g(vp) is negative and g(0) is positive, so the physical root is
    bracketed on [vp, 0] and bisection cannot pick the wrong quadratic root.
    """
    return shockley_id(idss_ma, vp_v, vgs_v) + vgs_v / rs_kohm


def solve_q_point(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
) -> dict:
    """Return {'idq_ma', 'vgsq_v', 'vdsq_v'} for the self-bias circuit.

    Solves g(vgs) = 0 on [vp_v, 0.0] by bisection to 1e-12 V.
    """
    lo = vp_v
    hi = 0.0
    g_lo = _self_bias_residual(idss_ma, vp_v, rs_kohm, lo)
    for _ in range(200):
        mid = (lo + hi) / 2.0
        g_mid = _self_bias_residual(idss_ma, vp_v, rs_kohm, mid)
        if abs(hi - lo) < 1e-12:
            lo = hi = mid
            break
        if (g_lo < 0.0) == (g_mid < 0.0):
            lo = mid
            g_lo = g_mid
        else:
            hi = mid
    vgsq_v = (lo + hi) / 2.0
    idq_ma = -vgsq_v / rs_kohm
    vdsq_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)
    return {"idq_ma": idq_ma, "vgsq_v": vgsq_v, "vdsq_v": vdsq_v}


def check_region(vgsq_v: float, vdsq_v: float, vp_v: float) -> str:
    """Return 'Saturation' when VDS > VGS - VP, else 'Model not applicable'."""
    if vdsq_v > vgsq_v - vp_v:
        return "Saturation"
    return "Model not applicable"
