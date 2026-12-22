# jfet-analyzer

เครื่องมือวิเคราะห์ **N-channel FET แบบ DC** ต่อยอดจาก Lab 05 (CLI) เป็น Web App
**Lab 06 — FET Bias & Q-Point Analyzer** (Flask server-rendered ไม่ใช้ JavaScript)

> เรียน: ENG29 2121
> - **Lab 05** — Individual JFET Project (งานเดี่ยว): CLI Shockley + Self-Bias
> - **Lab 06** — FET Bias & Q-Point Analyzer: Web App 3 ตระกูล FET × 9 วงจร EE01–EE09

## Lab 05 — CLI (jfet-analyzer)

เครื่องมือ CLI สำหรับวิเคราะห์ **N-channel JFET แบบ DC** ตามแบบจำลอง Shockley:
คำนวณ Transfer Characteristic, หา Q-point ของวงจร Self-Bias และตรวจว่าค่าที่ได้
ยังอยู่ในเงื่อนไขที่แบบจำลองใช้ได้หรือไม่

## ขอบเขต (Lab 05 CLI)

- Transfer curve `ID` (mA) เทียบ `VGS` (V) จาก `VP` ถึง `0 V` (81 จุด) + ไฟล์ `outputs/transfer_curve.png` (มีจุด Q ทำเครื่องหมายไว้บนกราฟ)
- ค่า `ID` ที่ `VGS` ค่าเดียว
- Self-bias Q-point: `IDQ`, `VGSQ`, `VDSQ`
- ตรวจ operating region และเตือนเมื่อแบบจำลองไม่ครอบคลุม
- ตรวจสอบ input และแจ้ง error ภาษาไทย

**ไม่รวม (Lab 05 CLI):** AC analysis, P-channel/other FET families, ผลของอุณหภูมิ, parameter sweep,
การ fit ค่าจาก datasheet, SPICE
(Lab 06 เพิ่ม Web UI, N-channel d-MOSFET/e-MOSFET และวงจร EE01–EE09 แยกต่างหาก)

## หน่วยที่ใช้ทั้งโปรแกรม

**`mA` / `kΩ` / `V` เท่านั้น** — ไม่มีการแปลงเป็น A หรือ Ω ที่ใดในโปรแกรม
เพราะ `mA × kΩ = V` ตรงตัว

| พารามิเตอร์ | หน่วย | เงื่อนไข |
|---|---|---|
| `IDSS` | mA | `> 0` |
| `VP` (= VGS(off)) | V | `< 0` (N-channel) |
| `VDD` | V | `> 0` |
| `RD` | kΩ | `> 0` |
| `RS` | kΩ | `> 0` |
| `VGS` | V | `VP ≤ VGS ≤ 0` |

`VGS < VP` ไม่ใช่ error แต่เป็นโหมด Cutoff (`ID = 0 mA`)

## ติดตั้ง

ต้องใช้ Python 3.10 ขึ้นไป (พัฒนาบน 3.15.2)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## รัน

```powershell
python -m src.cli --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --vgs -2
```

> ต้องรันจากโฟลเดอร์รากของโปรเจกต์ (`jfet-analyzer/`) และใช้ `-m src.cli`
> ไม่ใช่ `python src\cli.py` เพราะโค้ด import ผ่านแพ็กเกจ `src`

### ตัวอย่าง Output (จากรันจริง)

```
=== jfet-analyzer (หน่วย: mA, kΩ, V) ===
Input: IDSS = 8.000 mA, VP = -4.000 V, VDD = 15.000 V, RD = 2.000 kΩ, RS = 1.000 kΩ, VGS = -2.000 V

[Transfer Model]
ID @ VGS = -2.000 V = 2.000 mA
Curve: 81 points from VP (-4.000 V) to 0 V -> outputs/transfer_curve.png

[Self-Bias Q-Point]
VGSQ = -2.000 V
IDQ  = 2.000 mA
VDSQ = 9.000 V
Status: Saturation
```

### กรณีแบบจำลองใช้ไม่ได้ (VDD ต่ำ)

```powershell
python -m src.cli --idss 8 --vp -4 --vdd 6 --rd 2 --rs 1 --vgs -2
```

```
[Self-Bias Q-Point]
VGSQ = -2.000 V
IDQ  = 2.000 mA
VDSQ = 0.000 V
Status: Model not applicable
WARNING: UNRELIABLE — VDSQ = 0.000 V < VGSQ - VP = 2.000 V; แบบจำลอง Shockley ไม่ครอบคลุมกรณีนี้
```

ตัวเลขยังแสดงเพื่อให้เห็นว่าคำนวณถึง แต่มีป้าย `UNRELIABLE` — ห้ามรายงานว่าเป็น Q-point ที่เชื่อถือได้

### กรณี input ผิด

```powershell
python -m src.cli --idss 8 --vp 4 --vdd 15 --rd 2 --rs 1 --vgs -2
```

```
ERROR: VP ต้องติดลบ (N-channel) และต้องไม่เป็นศูนย์ [V]
```
(exit code = `2`, ไม่พิมพ์ผลลัพธ์ใด ๆ)

## Lab 06 — FET Bias & Q-Point Analyzer (Web App)

Web App สำหรับวิเคราะห์ **DC Operating Point** ของ N-channel FET 3 ตระกูล
(JFET / d-MOSFET / e-MOSFET) × 9 วงจร EE01–EE09:

| ตระกูล | วงจรไบอัส |
|---|---|
| JFET | Fixed Bias (EE01), Self-Bias (EE02), Voltage-Divider (EE03) |
| d-MOSFET | Fixed Bias (EE04), Self-Bias (EE05), Voltage-Divider (EE06) |
| e-MOSFET | Fixed Bias (EE07), Voltage-Divider (EE08), Drain-to-Gate Feedback (EE09) |

### รัน Web App

```powershell
python -m flask --app src.webapp run --debug
```

เปิด `http://127.0.0.1:5000/` (ต้องรันจากโฟลเดอร์รากของโปรเจกต์)

### คุณสมบัติ

- ฟอร์ม SSR ล้วน (ไม่ใช้ JavaScript) เปลี่ยนชนิด FET / วงจรไบอัส / ชุดทดลอง EE01–EE09
  ผ่านลิงก์ `GET` เช่น `/?device=emos`, `/?device=jfet&bias=divider`, `/?case=EE09`
- แสดงเฉพาะช่องที่ใช้กับโหมดที่เลือก
- คำนวณและแสดง `IDQ`, `VGSQ`, `VDSQ`, `VG`, `VS`, `VD` พร้อมหน่วย `mA` / `V`
  สมการพร้อมค่าที่แทน, Operating Status และ Warning
- กราฟ SVG 2 รูป: Transfer Characteristic + Bias Line (แกน `VGS–ID`) และ
  DC Drain Load Line (แกน `VDS–ID`) พร้อมจุด Q ตรงกับตัวเลข
- Schematic SVG แยกสัญลักษณ์ JFET / d-MOSFET / e-MOSFET และวงจร Fixed / Self /
  Divider / Feedback
- Validation ภาษาไทย, error ไม่มีผลลัพธ์/กราฟเก่าค้าง, เตือน `UNRELIABLE` เมื่ออยู่ใน
  Cutoff / Model not applicable และแสดง `No physical root` โดยไม่ยืนยันว่าเป็น Q-point
- หลักฐานการตรวจสอบ Expected (คำนวณมือ) vs Observed (รันจริง) ดูที่
  [`docs/lab06-validation.md`](docs/lab06-validation.md)

## ทดสอบ

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Results: **Ran 86 tests — OK** (24 tests ของ Lab 05 + 62 tests ของ Lab 06)

## โครงสร้าง

```
docs/ideas.md                       Before AI + AI Review (Lab 05)
docs/design.md                      Requirements, Contract, Architecture diagram (Lab 05)
docs/validation.md                   Validation cases — hand calc vs observed (Lab 05)
docs/lab06-validation.md             Lab 06 Expected vs Observed + ER-01..ER-06
docs/superpowers/specs/             Lab 06 design spec
docs/superpowers/plans/             Implementation plans
src/jfet_model.py                   Shockley transfer + curve points (Lab 05)
src/self_bias.py                    bisection Q-point + region check (Lab 05)
src/validate.py                     CLI input validation (Thai errors, Lab 05)
src/plot.py                         matplotlib PNG (Lab 05)
src/cli.py                          CLI entry point (Lab 05)
src/fet_device.py                   JFET/d-MOSFET/e-MOSFET device models (Lab 06)
src/fet_bias.py                     DC bias solver 9 combos + status/warning (Lab 06)
src/fet_validate.py                 Web form validation (Lab 06)
src/fet_graphs.py                   Transfer/Bias + Load Line SVG (Lab 06)
src/schematic.py                    Circuit schematic SVG (Lab 06)
src/webapp.py                       Flask routes + EE01–EE09 presets (Lab 06)
templates/lab06.html                Lab 06 page (Jinja, no JS)
static/lab06.css                    Lab 06 styling
tests/                              86 unittest cases (24 Lab 05 + 62 Lab 06)
outputs/transfer_curve.png          generated graph (Lab 05)
requirements.txt                    matplotlib>=3.8 + flask>=3.0
```

## ส่งงาน (Step 8)

นักศึกษา commit เองผ่าน GitHub Desktop (agent ไม่รัน `git commit`) แล้ว push ไป repository
ใหม่ของตนเอง ตามคำสั่งในใบงาน จากนั้นคัด SHA จาก `git rev-parse HEAD` ส่ง Moodle

## อ้างอิง

- Shockley equation: `ID = IDSS(1 − VGS/VP)²`, `VP = VGS(off) < 0`, ใช้ได้เฉพาะ `VP ≤ VGS ≤ 0`
- Self-bias: `VGS = −ID·RS`, `VD = VDD − ID·RD`, `VDS = VDD − ID(RD + RS)`
- Saturation condition: `VDS ≥ VGS − VP`
