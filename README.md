# jfet-analyzer

เครื่องมือ CLI สำหรับวิเคราะห์ **N-channel JFET แบบ DC** ตามแบบจำลอง Shockley:
คำนวณ Transfer Characteristic, หา Q-point ของวงจร Self-Bias และตรวจว่าค่าที่ได้
ยังอยู่ในเงื่อนไขที่แบบจำลองใช้ได้หรือไม่

> เรียน: ENG29 2121 Lab 05 — Individual JFET Project (งานเดี่ยว)

## ขอบเขต

- Transfer curve `ID` (mA) เทียบ `VGS` (V) จาก `VP` ถึง `0 V` (81 จุด) + ไฟล์ `outputs/transfer_curve.png` (มีจุด Q ทำเครื่องหมายไว้บนกราฟ)
- ค่า `ID` ที่ `VGS` ค่าเดียว
- Self-bias Q-point: `IDQ`, `VGSQ`, `VDSQ`
- ตรวจ operating region และเตือนเมื่อแบบจำลองไม่ครอบคลุม
- ตรวจสอบ input และแจ้ง error ภาษาไทย

**ไม่รวม:** AC analysis, MOSFET/P-channel, ผลของอุณหภูมิ, parameter sweep,
การ fit ค่าจาก datasheet, Web UI, SPICE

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

ต้องใช้ Python 3.10 ขึ้นไป (พัฒนาบน 3.14.2)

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

## ทดสอบ

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
Results: **Ran 24 tests — OK**

## โครงสร้าง

```
docs/ideas.md                       Before AI + AI Review
docs/design.md                      Requirements, Contract, Architecture diagram
docs/validation.md                   Validation cases — hand calc vs observed
docs/superpowers/plans/             Implementation plan
src/jfet_model.py                   Shockley transfer + curve points
src/self_bias.py                    bisection Q-point + region check
src/validate.py                     input validation (Thai errors)
src/plot.py                         matplotlib PNG
src/cli.py                          entry point
tests/                              24 unittest cases (รวม test_plot.py)
outputs/transfer_curve.png          generated graph
requirements.txt                    matplotlib>=3.8
```

## ส่งงาน (Step 8)

นักศึกษา commit เองผ่าน GitHub Desktop (agent ไม่รัน `git commit`) แล้ว push ไป repository
ใหม่ของตนเอง ตามคำสั่งในใบงาน จากนั้นคัด SHA จาก `git rev-parse HEAD` ส่ง Moodle

## อ้างอิง

- Shockley equation: `ID = IDSS(1 − VGS/VP)²`, `VP = VGS(off) < 0`, ใช้ได้เฉพาะ `VP ≤ VGS ≤ 0`
- Self-bias: `VGS = −ID·RS`, `VD = VDD − ID·RD`, `VDS = VDD − ID(RD + RS)`
- Saturation condition: `VDS ≥ VGS − VP`
