"""Flask web app for the Lab 06 FET Bias & Q-Point Analyzer."""

from __future__ import annotations

import os

from flask import Flask, render_template, request

from src.fet_bias import solve_q_point
from src.fet_graphs import load_line_svg, transfer_bias_svg
from src.fet_validate import (
    BIASES_BY_DEVICE,
    DEFAULT_BIAS,
    DEVICES,
    SUPPORTED_COMBOS,
    parse_case,
)
from src.schematic import bias_schematic_svg
from src.validate import ValidationError

DEVICE_LABELS = {"jfet": "JFET", "dmos": "d-MOSFET", "emos": "e-MOSFET"}
BIAS_LABELS = {
    "fixed": "Fixed Bias",
    "self": "Self-Bias",
    "divider": "Voltage-Divider Bias",
    "feedback": "Drain-to-Gate Feedback",
}

# Reference input values from the Lab 06 worksheet. EE01 and EE05 are chosen
# here to give a normal forward-active/saturation Q-point.
CASES = {
    "EE01": {
        "device": "jfet",
        "bias": "fixed",
        "vdd_v": "15",
        "rd_kohm": "2",
        "idss_ma": "8",
        "vp_v": "-4",
        "vg_v": "-2",
    },
    "EE02": {
        "device": "jfet",
        "bias": "self",
        "vdd_v": "15",
        "rd_kohm": "2",
        "rs_kohm": "1",
        "idss_ma": "8",
        "vp_v": "-4",
    },
    "EE03": {
        "device": "jfet",
        "bias": "divider",
        "vdd_v": "15",
        "rd_kohm": "1",
        "rs_kohm": "1",
        "idss_ma": "8",
        "vp_v": "-4",
        "r1_kohm": "400",
        "r2_kohm": "100",
    },
    "EE04": {
        "device": "dmos",
        "bias": "fixed",
        "vdd_v": "15",
        "rd_kohm": "0.5",
        "idss_ma": "8",
        "vp_v": "-4",
        "vg_v": "1",
    },
    "EE05": {
        "device": "dmos",
        "bias": "self",
        "vdd_v": "15",
        "rd_kohm": "2",
        "rs_kohm": "1",
        "idss_ma": "8",
        "vp_v": "-4",
    },
    "EE06": {
        "device": "dmos",
        "bias": "divider",
        "vdd_v": "15",
        "rd_kohm": "0.5",
        "rs_kohm": "0.2",
        "idss_ma": "8",
        "vp_v": "-4",
        "r1_kohm": "400",
        "r2_kohm": "100",
    },
    "EE07": {
        "device": "emos",
        "bias": "fixed",
        "vdd_v": "15",
        "rd_kohm": "2",
        "vt_v": "2",
        "k_ma_per_v2": "1",
        "vg_v": "4",
    },
    "EE08": {
        "device": "emos",
        "bias": "divider",
        "vdd_v": "15",
        "rd_kohm": "2",
        "rs_kohm": "0.5",
        "vt_v": "2",
        "k_ma_per_v2": "0.5",
        "r1_kohm": "200",
        "r2_kohm": "100",
    },
    "EE09": {
        "device": "emos",
        "bias": "feedback",
        "vdd_v": "12",
        "rd_kohm": "2",
        "vt_v": "2",
        "k_ma_per_v2": "1",
    },
}

_PAIR_TO_CASE = {
    (case["device"], case["bias"]): code for code, case in CASES.items()
}


def _case_values(code: str) -> dict[str, str]:
    return {
        key: value
        for key, value in CASES[code].items()
        if key not in ("device", "bias")
    }


def _default_values(device: str, bias: str) -> dict[str, str]:
    return dict(_case_values(_PAIR_TO_CASE[(device, bias)]))


def _base_context(
    device: str,
    bias: str,
    values: dict,
    error: str | None = None,
) -> dict:
    return {
        "device": device,
        "bias": bias,
        "device_label": DEVICE_LABELS[device],
        "bias_label": BIAS_LABELS[bias],
        "values": values,
        "error": error,
        "result": None,
        "graphs": None,
        "schematic_svg": None,
        "device_links": [
            {
                "device": d,
                "label": DEVICE_LABELS[d],
                "bias": DEFAULT_BIAS[d],
                "url": f"/?device={d}&bias={DEFAULT_BIAS[d]}",
            }
            for d in DEVICES
        ],
        "bias_links": [
            {
                "bias": b,
                "label": BIAS_LABELS[b],
                "url": f"/?device={device}&bias={b}",
            }
            for b in BIASES_BY_DEVICE[device]
        ],
        "case_links": [
            {
                "code": code,
                "device": CASES[code]["device"],
                "bias": CASES[code]["bias"],
                "url": f"/?case={code}",
            }
            for code in CASES
        ],
    }


def _resolve_get(args) -> tuple[str, str, dict[str, str], str | None]:
    case = (args.get("case") or "").strip()
    if case:
        if case in CASES:
            device = CASES[case]["device"]
            bias = CASES[case]["bias"]
            return device, bias, _case_values(case), None
        return (
            "jfet",
            "self",
            _default_values("jfet", "self"),
            f"ไม่พบชุดทดลอง '{case}' (รองรับ EE01–EE09)",
        )

    raw_device = (args.get("device") or "jfet").strip()
    raw_bias = (args.get("bias") or "").strip()

    if raw_device not in DEVICES:
        return (
            "jfet",
            "self",
            _default_values("jfet", "self"),
            f"ไม่รู้จักชนิด FET '{raw_device}' (รองรับ jfet, dmos, emos)",
        )

    device = raw_device
    if not raw_bias:
        bias = DEFAULT_BIAS[device]
        return device, bias, _default_values(device, bias), None

    if (device, raw_bias) not in SUPPORTED_COMBOS:
        fallback_bias = DEFAULT_BIAS[device]
        return (
            device,
            fallback_bias,
            _default_values(device, fallback_bias),
            f"ไม่รองรับวงจรไบอัส '{raw_bias}' กับ FET ชนิด '{device}'",
        )

    return device, raw_bias, _default_values(device, raw_bias), None


def create_app() -> Flask:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = Flask(
        __name__,
        template_folder=os.path.join(base_dir, "templates"),
        static_folder=os.path.join(base_dir, "static"),
    )

    def fmt3(value) -> str:
        if value is None:
            return "—"
        return f"{round(float(value), 3) + 0.0:.3f}"

    app.add_template_filter(fmt3, "fmt3")

    @app.route("/", methods=["GET", "POST"])
    def index():
        if request.method == "GET":
            device, bias, values, error = _resolve_get(request.args)
            ctx = _base_context(device, bias, values, error)
            return render_template("lab06.html", **ctx)

        device = (request.form.get("device") or "").strip()
        bias = (request.form.get("bias") or "").strip()
        values = request.form.to_dict()

        if device not in DEVICES:
            error = f"ไม่รู้จักชนิด FET '{device}' (รองรับ jfet, dmos, emos)"
            ctx = _base_context(
                "jfet", "self", _default_values("jfet", "self"), error
            )
            return render_template("lab06.html", **ctx)

        if (device, bias) not in SUPPORTED_COMBOS:
            fallback_bias = DEFAULT_BIAS[device]
            error = f"ไม่รองรับวงจรไบอัส '{bias}' กับ FET ชนิด '{device}'"
            ctx = _base_context(
                device,
                fallback_bias,
                _default_values(device, fallback_bias),
                error,
            )
            return render_template("lab06.html", **ctx)

        try:
            p = parse_case(device, bias, request.form)
        except ValidationError as exc:
            ctx = _base_context(device, bias, values, str(exc))
            return render_template("lab06.html", **ctx)

        try:
            result = solve_q_point(device, bias, p)
        except ValueError as exc:
            ctx = _base_context(device, bias, values, str(exc))
            return render_template("lab06.html", **ctx)

        if device in ("jfet", "dmos"):
            dparams = {"idss_ma": p["idss_ma"], "vp_v": p["vp_v"]}
        else:
            dparams = {"vt_v": p["vt_v"], "k_ma_per_v2": p["k_ma_per_v2"]}

        graphs = {
            "transfer": transfer_bias_svg(device, dparams, p, result),
            "load": load_line_svg(
                p["vdd_v"], p["rd_kohm"], p["rs_kohm"], result
            ),
        }
        schematic_svg = bias_schematic_svg(device, bias, p)

        ctx = _base_context(device, bias, values, None)
        ctx["result"] = result
        ctx["graphs"] = graphs
        ctx["schematic_svg"] = schematic_svg
        return render_template("lab06.html", **ctx)

    return app


app = create_app()
