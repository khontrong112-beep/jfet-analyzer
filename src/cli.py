"""Command-line entry point for jfet-analyzer.

Unit system: currents in mA, voltages in V, resistances in kOhm.
"""

from __future__ import annotations

import sys

from src.jfet_model import curve_points, shockley_id
from src.plot import save_transfer_curve
from src.self_bias import check_region, solve_q_point
from src.validate import ValidationError, parse_argv

CURVE_POINTS = 81
OUTPUT_PATH = "outputs/transfer_curve.png"


def _fmt(value: float) -> str:
    """Format to 3 decimals; never print '-0.000' for a rounded zero."""
    return f"{round(value, 3) + 0.0:.3f}"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    try:
        p = parse_argv(args)
    except ValidationError as exc:
        print(f"ERROR: {exc}")
        return 2

    id_at_vgs = shockley_id(p.idss_ma, p.vp_v, p.vgs_v)
    points = curve_points(p.idss_ma, p.vp_v, CURVE_POINTS)
    q = solve_q_point(p.vdd_v, p.rd_kohm, p.rs_kohm, p.idss_ma, p.vp_v)
    status = check_region(q["vgsq_v"], q["vdsq_v"], p.vp_v)
    save_transfer_curve(
        points,
        OUTPUT_PATH,
        q_point=(q["vgsq_v"], q["idq_ma"]),
        status=status,
    )

    print("=== jfet-analyzer (หน่วย: mA, kΩ, V) ===")
    print(
        f"Input: IDSS = {_fmt(p.idss_ma)} mA, VP = {_fmt(p.vp_v)} V, "
        f"VDD = {_fmt(p.vdd_v)} V, RD = {_fmt(p.rd_kohm)} kΩ, "
        f"RS = {_fmt(p.rs_kohm)} kΩ, VGS = {_fmt(p.vgs_v)} V"
    )
    print()
    print("[Transfer Model]")
    print(f"ID @ VGS = {_fmt(p.vgs_v)} V = {_fmt(id_at_vgs)} mA")
    print(
        f"Curve: {CURVE_POINTS} points from VP ({_fmt(p.vp_v)} V) to 0 V "
        f"-> {OUTPUT_PATH}"
    )
    print()
    print("[Self-Bias Q-Point]")
    print(f"VGSQ = {_fmt(q['vgsq_v'])} V")
    print(f"IDQ  = {_fmt(q['idq_ma'])} mA")
    print(f"VDSQ = {_fmt(q['vdsq_v'])} V")
    print(f"Status: {status}")
    if status != "Saturation":
        v_limit = q["vgsq_v"] - p.vp_v
        print(
            "WARNING: UNRELIABLE — "
            f"VDSQ = {_fmt(q['vdsq_v'])} V < VGSQ - VP = {_fmt(v_limit)} V; "
            "แบบจำลอง Shockley ไม่ครอบคลุมกรณีนี้"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
