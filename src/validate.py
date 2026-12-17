"""Command-line input parsing and validation in Thai.

Unit system: currents in mA, voltages in V, resistances in kOhm.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass


class ValidationError(Exception):
    """Raised when the user's input is malformed or out of range."""


@dataclass
class Params:
    idss_ma: float
    vp_v: float
    vdd_v: float
    rd_kohm: float
    rs_kohm: float
    vgs_v: float


class _ThaiParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        if "invalid float value" in message:
            raise ValidationError("ค่าที่กรอกต้องเป็นตัวเลข (ไม่ใช่ข้อความหรือค่าว่าง)")
        if "required" in message:
            raise ValidationError(
                "กรุณากรอกพารามิเตอร์ให้ครบ: IDSS, VP, VDD, RD, RS, VGS"
            )
        raise ValidationError(f"รูปแบบคำสั่งไม่ถูกต้อง: {message}")


def _build_parser() -> argparse.ArgumentParser:
    parser = _ThaiParser(
        prog="jfet-analyzer",
        description="N-channel JFET self-bias analyzer (หน่วย: mA, kΩ, V)",
        add_help=True,
    )
    parser.add_argument("--idss", type=float, required=True, metavar="mA", help="IDSS [mA] (> 0)")
    parser.add_argument("--vp", type=float, required=True, metavar="V", help="VP = VGS(off) [V] (< 0)")
    parser.add_argument("--vdd", type=float, required=True, metavar="V", help="VDD [V] (> 0)")
    parser.add_argument("--rd", type=float, required=True, metavar="kOhm", help="RD [kΩ] (> 0)")
    parser.add_argument("--rs", type=float, required=True, metavar="kOhm", help="RS [kΩ] (> 0)")
    parser.add_argument("--vgs", type=float, required=True, metavar="V", help="VGS [V] (VP ≤ VGS ≤ 0)")
    return parser


def parse_argv(argv: list[str]) -> Params:
    """Parse argv into Params, raising ValidationError on any invalid input."""
    ns = _build_parser().parse_args(argv)
    if ns.idss <= 0:
        raise ValidationError("IDSS ต้องมากกว่า 0 [mA]")
    if ns.vp >= 0:
        raise ValidationError("VP ต้องติดลบ (N-channel) และต้องไม่เป็นศูนย์ [V]")
    if ns.vdd <= 0:
        raise ValidationError("VDD ต้องมากกว่า 0 [V]")
    if ns.rd <= 0:
        raise ValidationError("RD ต้องมากกว่า 0 [kΩ]")
    if ns.rs <= 0:
        raise ValidationError("RS ต้องมากกว่า 0 [kΩ]")
    if ns.vgs > 0:
        raise ValidationError("VGS ต้องไม่มากกว่า 0 V (นอกขอบเขตของ Lab 5)")
    # VGS < VP is NOT an error: the device is simply in cutoff (ID = 0).
    return Params(
        idss_ma=ns.idss,
        vp_v=ns.vp,
        vdd_v=ns.vdd,
        rd_kohm=ns.rd,
        rs_kohm=ns.rs,
        vgs_v=ns.vgs,
    )
