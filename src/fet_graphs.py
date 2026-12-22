"""SVG graphs for the Lab 06 FET bias analyzer.

Returns inline SVG strings (no XML prolog) so the template can embed them.
"""

from __future__ import annotations

import io

from src.fet_device import threshold_v, transfer_curve

_DEVICE_LABELS = {"jfet": "JFET", "dmos": "d-MOSFET", "emos": "e-MOSFET"}
_BIAS_LABELS = {
    "fixed": "Fixed Bias",
    "self": "Self-Bias",
    "divider": "Voltage-Divider Bias",
    "feedback": "Drain-to-Gate Feedback",
}


def _fmt(value: float) -> str:
    return f"{round(value, 3) + 0.0:.3f}"


def _figure_to_inline_svg(fig) -> str:
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib.backends.backend_svg import FigureCanvasSVG

    FigureCanvasSVG(fig)
    buf = io.BytesIO()
    fig.savefig(buf, format="svg", metadata={"Date": None})
    svg = buf.getvalue().decode("utf-8")
    start = svg.find("<svg")
    if start > 0:
        svg = svg[start:]
    return svg


def _make_figure():
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib.figure import Figure

    return Figure(figsize=(7.0, 4.2))


def _bias_line_params(device: str, bias: str, p: dict) -> tuple[float, float]:
    """Return (m, q) for ID = m*VGS + q. Fixed bias is handled separately."""
    if bias == "self":
        return -1.0 / p["rs_kohm"], 0.0
    if bias == "divider":
        vg = p["vdd_v"] * p["r2_kohm"] / (p["r1_kohm"] + p["r2_kohm"])
        return -1.0 / p["rs_kohm"], vg / p["rs_kohm"]
    return -1.0 / p["rd_kohm"], p["vdd_v"] / p["rd_kohm"]


def transfer_bias_svg(
    device: str,
    params: dict,
    p: dict,
    q: dict | None = None,
) -> str:
    """Draw the device transfer curve and the circuit bias line on VGS-ID axes."""
    bias = (q or {}).get("bias")
    if not bias:
        if "r1_kohm" in p and "r2_kohm" in p:
            bias = "divider"
        elif "vg_v" in p and p.get("rs_kohm", 0.0) == 0.0:
            bias = "fixed"
        elif p.get("rs_kohm", 0.0) > 0.0:
            bias = "self"
        elif "rd_kohm" in p:
            bias = "feedback"
        else:
            bias = "fixed"

    vth = threshold_v(device, params)
    vgsq = q.get("vgsq_v") if q else None
    idq = q.get("idq_ma") if q else None
    q_ok = vgsq is not None and idq is not None
    vg = p.get("vg_v")
    is_fixed = bias == "fixed"

    if device == "jfet":
        lo, hi = vth, 0.0
        if is_fixed and vg is not None:
            lo, hi = min(lo, vg), max(hi, vg)
        if q_ok:
            lo, hi = min(lo, vgsq), max(hi, vgsq)
    elif device == "dmos":
        lo = vth
        hi = max(0.0, vgsq if q_ok else 0.0, vg if is_fixed and vg is not None else 0.0) + 1.0
        if is_fixed and vg is not None:
            lo = min(lo, vg)
        if q_ok:
            lo = min(lo, vgsq)
            hi = max(hi, vgsq + 0.5, 1.0)
    else:  # emos
        lo = min(0.0, vg if is_fixed and vg is not None else 0.0)
        hi = max(vth, vgsq if q_ok else vth, vg if is_fixed and vg is not None else vth) + 1.0
        if q_ok:
            lo = min(lo, vgsq)
        if hi <= lo + 0.5:
            hi = lo + 0.5

    points = transfer_curve(device, params, lo, hi, 121)
    max_curve = max((y for _, y in points), default=0.0)

    if is_fixed:
        if vg is None:
            vg = p.get("vg_v", 0.0)
        line_max = max(max_curve, 0.0)
        line_at_lo = line_at_hi = 0.0
    else:
        m, q_int = _bias_line_params(device, bias, p)
        line_at_lo = m * lo + q_int
        line_at_hi = m * hi + q_int
        line_max = max(0.0, line_at_lo, line_at_hi)

    y_top = max(max_curve, line_max, idq if q_ok else 0.0, 1.0) * 1.15

    fig = _make_figure()
    ax = fig.add_subplot(111)
    xs = [pt[0] for pt in points]
    ys = [pt[1] for pt in points]
    curve_label = (
        "JFET Shockley"
        if device == "jfet"
        else ("d-MOSFET Shockley" if device == "dmos" else "e-MOSFET Square-law")
    )
    ax.plot(xs, ys, linewidth=2.2, label=curve_label)

    if is_fixed:
        ax.plot([vg, vg], [0.0, y_top], linewidth=1.8, linestyle="--", color="tab:blue", label="Bias line")
    else:
        ax.plot([lo, hi], [line_at_lo, line_at_hi], linewidth=1.8, linestyle="--", color="tab:blue", label="Bias line")

    ax.set_xlim(lo, hi)
    ax.set_ylim(0.0, y_top)
    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.set_title(f"{_DEVICE_LABELS[device]} Transfer Characteristic & Bias Line - {_BIAS_LABELS.get(bias, bias)}")
    ax.grid(True, linestyle="--", alpha=0.35)

    if q_ok:
        status = (q or {}).get("status", "")
        reliable = status == "Saturation"
        colour = "tab:red" if reliable else "tab:orange"
        ax.plot(
            [vgsq],
            [idq],
            marker="o",
            color=colour,
            markersize=7,
            linestyle="none",
            label="Q-point",
        )
        ax.axvline(vgsq, color=colour, linestyle=":", linewidth=1.0, alpha=0.7)
        ax.axhline(idq, color=colour, linestyle=":", linewidth=1.0, alpha=0.7)
        label = f"Q (VGSQ = {_fmt(vgsq)} V, IDQ = {_fmt(idq)} mA)"
        if status and not reliable:
            label += f" - {status}"
        ax.annotate(
            label,
            xy=(vgsq, idq),
            xytext=(10, 10),
            textcoords="offset points",
            color=colour,
            fontsize=9,
        )

    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    return _figure_to_inline_svg(fig)


def load_line_svg(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    q: dict | None = None,
) -> str:
    """Draw the DC drain load line on VDS-ID axes, with an optional Q marker."""
    vdsq = q.get("vdsq_v") if q else None
    idq = q.get("idq_ma") if q else None
    q_ok = vdsq is not None and idq is not None

    i_short = vdd_v / (rd_kohm + rs_kohm)

    fig = _make_figure()
    ax = fig.add_subplot(111)
    ax.plot([0.0, vdd_v], [i_short, 0.0], linewidth=2.2, label="DC load line")
    ax.set_xlabel("VDS (V)")
    ax.set_ylabel("ID (mA)")
    ax.set_title("DC Drain Load Line")
    ax.grid(True, linestyle="--", alpha=0.35)

    left = min(0.0, vdsq) if q_ok else 0.0
    right = max(vdd_v, vdsq if q_ok else vdd_v, 1.0)
    span = max(right - left, 1.0)
    if left < 0.0:
        ax.set_xlim(left - 0.08 * span, right + 0.08 * span)
    else:
        ax.set_xlim(0.0, right + 0.08 * span)

    top = max(i_short, idq if q_ok else 0.0, 1.0) * 1.15
    bottom = min(0.0, idq if q_ok else 0.0)
    if bottom < 0.0:
        bottom -= 0.08 * max(top - bottom, 1.0)
    ax.set_ylim(bottom, top)

    if q_ok:
        status = (q or {}).get("status", "")
        reliable = status == "Saturation"
        colour = "tab:red" if reliable else "tab:orange"
        ax.plot(
            [vdsq],
            [idq],
            marker="o",
            color=colour,
            markersize=7,
            linestyle="none",
            label="Q-point",
        )
        ax.axvline(vdsq, color=colour, linestyle=":", linewidth=1.0, alpha=0.7)
        ax.axhline(idq, color=colour, linestyle=":", linewidth=1.0, alpha=0.7)
        label = f"Q (VDSQ = {_fmt(vdsq)} V, IDQ = {_fmt(idq)} mA)"
        if status and not reliable:
            label += f" - {status}"
        ax.annotate(
            label,
            xy=(vdsq, idq),
            xytext=(10, 10),
            textcoords="offset points",
            color=colour,
            fontsize=9,
        )

    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    return _figure_to_inline_svg(fig)
