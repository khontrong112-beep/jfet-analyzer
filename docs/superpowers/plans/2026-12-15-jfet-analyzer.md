# jfet-analyzer Implementation Plan

**Goal:** CLI ที่รับพารามิเตอร์ N-channel JFET แล้วคืน ID ที่ VGS ที่กำหนด, Q-point ของ self-bias,
Transfer Curve เป็นไฟล์ PNG และ Status ที่บอกว่าแบบจำลอง Shockley ยังใช้ได้หรือไม่

**Architecture:** แยก 5 โมดูลตามหน้าที่ — `validate` (ตรวจ input), `jfet_model` (สมการ Shockley),
`self_bias` (bisection + region check), `plot` (matplotlib), `cli` (argparse + พิมพ์ผล)
ทุกโมดูลรับ/คืนค่าในหน่วย `mA / kΩ / V` เท่านั้น ไม่มีการแปลงหน่วยที่ใดเลย

**Tech Stack:** Python 3.14.2 (stdlib) + matplotlib · unittest (stdlib)
**Spec:** `docs/design.md`

## Global Constraints

- หน่วยทั้งระบบ: `mA` / `kΩ` / `V` — ห้ามแปลงเป็น A หรือ Ω
- `VP` ต้อง `< 0` เสมอ (N-channel) — `VP ≥ 0` คือ error
- `VGS < VP` → `ID = 0` (Cutoff) **ไม่ใช่ error**
- `VGS > 0` → error (นอกขอบเขต Lab 5)
- ข้อความ error เป็นภาษาไทย และต้องไม่มีผลลัพธ์ใด ๆ พิมพ์ก่อน error
- จำนวนจุด Transfer Curve คงที่ 81 จุด
- Warning: `VDSQ < VGSQ − VP` → `Status = Model not applicable` + พิมพ์ `UNRELIABLE` แต่ยังโชว์ตัวเลข
- Agent ห้ามรัน `git commit` — ขั้น commit เป็นของนักศึกษา

---

- [x] **Task 1: `src/jfet_model.py`** — `shockley_id(idss_ma, vp_v, vgs_v) -> float`,
  `curve_points(idss_ma, vp_v, n=81) -> list[tuple[float,float]]`.
  เทสต์ `tests/test_jfet_model.py` (6): VGS=0→IDSS, VGS=VP→0, VGS=−2→2 mA,
  ค่าต่ำกว่า VP→cutoff, ค่าบวก→ValueError, 81 จุดEndpoint ถูกต้อง

- [x] **Task 2: `src/self_bias.py`** — `_self_bias_residual()`, `solve_q_point(...)` ด้วย bisection
  บนช่วง `[VP, 0]`, `check_region(vgsq_v, vdsq_v, vp_v) -> str`.
  เทสต์ `tests/test_self_bias.py` (6): nominal (IDQ=2, VGSQ=−2, VDSQ=9),
  consistency `VGSQ = −IDQ·RS`, VDD ต่ำยัง solve ได้แต่ region fail, saturation/boundary/negative VDS

- [x] **Task 3: `src/validate.py`** — `ValidationError`, `Params`, `_ThaiParser`,
  `parse_argv(argv) -> Params`.
  เทสต์ `tests/test_validate.py` (5): valid, VP บวก, RS=0, VGS บวก, ตัวอักษร

- [x] **Task 4: `src/plot.py` + `src/cli.py`** — `save_transfer_curve(points, path)`,
  `main(argv)` + `_fmt()` กัน `-0.000`.
  เทสต์ `tests/test_cli.py` (4): Q-point มีหน่วย, warning, ไม่โชว์ −0.000, error ไม่มีผลลัพธ์
  รันจริง: `python -m src.cli ...` (ไม่ใช่ `python src\cli.py` เพราะ import ผ่านแพ็กเกจ `src`)

- [x] **Task 5: รันทั้งชุด + `README.md`** — `python -m unittest discover -s tests` → 24 tests OK
  เขียน README พร้อม output จริง
