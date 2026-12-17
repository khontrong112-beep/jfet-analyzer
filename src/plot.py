"""Plot the N-channel JFET transfer characteristic to a PNG file."""

from __future__ import annotations

import os


def save_transfer_curve(
    points: list[tuple[float, float]],
    path: str,
    q_point: tuple[float, float] | None = None,
    status: str | None = None,
) -> None:
    """Save ID (mA) vs VGS (V) for the given (vgs_v, id_ma) points to path.

    If q_point is given as (VGSQ [V], IDQ [mA]), mark it on the curve with
    guide lines and a label. A non-Saturation status is shown on the label
    and changes the marker colour to orange.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    xs = [p[0] for p in points]
    ys = [p[1] for p in points]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(xs, ys, linewidth=2.0, label="Shockley")
    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.set_title("N-channel JFET Transfer Characteristic (Shockley)")
    ax.grid(True, linestyle="--", alpha=0.4)

    if q_point is not None:
        vgsq_v, idq_ma = q_point
        reliable = status == "Saturation"
        colour = "tab:red" if reliable else "tab:orange"
        ax.plot([vgsq_v], [idq_ma], marker="o", color=colour,
                markersize=7, linestyle="none", label="Q-point")
        ax.axvline(vgsq_v, color=colour, linestyle=":", linewidth=1.0, alpha=0.7)
        ax.axhline(idq_ma, color=colour, linestyle=":", linewidth=1.0, alpha=0.7)
        label = f"Q ({vgsq_v:.3f} V, {idq_ma:.3f} mA)"
        if not reliable and status:
            label += f" — {status}"
        ax.annotate(label, xy=(vgsq_v, idq_ma), xytext=(10, 10),
                    textcoords="offset points", color=colour, fontsize=9)
        ax.legend(loc="lower right")

    fig.tight_layout()

    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)
