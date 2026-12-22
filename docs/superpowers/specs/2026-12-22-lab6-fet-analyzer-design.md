# Lab 06 — FET Bias & Q-Point Analyzer · Design

วันที่: 22 ธ.ค. 2569 · ต่อยอดจาก repo `jfet-analyzer` (Lab 05)
ผู้เขียน: นักศึกษา (B6806514) + ร่างโดย AI ตามที่อนุมัติแนวทาง

## 1. Intent / Why

Lab 06 ต้องการให้ผู้ใช้ (**นักศึกษา Engineering Electronics**) เปิดเว็บ เลือกชนิด FET และวงจรไบอัส
กรอกค่าพารามิเตอร์ แล้วเห็น **จุด Q** ที่คำนวณจริงพร้อม **กราฟจุดตัดสองสมการ** และ
**Drain Load Line** เพื่ออธิบายได้ว่าทำไมจุดทำงานจึงอยู่ตรงนั้น ไม่ใช่แค่ได้ตัวเลข

Lab 05 ทำได้แค่ JFET Self-Bias ผ่าน CLI — Lab 06 จึงต่อยอดเป็น Web App ที่ครอบคลุม
**3 ตระกูล FET × 9 วงจร (EE01–EE09)** ตามใบงาน

## 2. Goals / Non-goals / Anti-goals

**Goals**
- รองรับ EE01–EE09 ครบ: JFET (fixed/self/divider), d-MOSFET (fixed/self/divider), e-MOSFET (fixed/divider/feedback)
- คืน `IDQ [mA], VGSQ [V], VDSQ [V]`, `VG, VS, VD [V]`, Device & Bias Method, Operating Status
- เลือกรากทางฟิสิกส์ถูกต้อง; แยกสถานะ `Saturation` / `Cutoff` / `Model not applicable` (พร้อม warning) / input error
- กราฟ Transfer × Bias Line และ DC Drain Load Line ที่มีจุด Q ตรงกับผลคำนวณ
- Schematic ต่อตรงกับชนิด FET และวงจรที่เลือก (JFET ≠ MOSFET, Feedback ≠ Self-Bias)
- เปลี่ยน input แล้วผล/กราฟเปลี่ยนตาม (ER-01: ไม่มีผลค้างจาก input ชุดก่อน)
- ของเดิม Lab 05 (CLI + 24 tests) ต้องไม่พัง

**Non-goals (ไมทำใน Lab นี้)**
- AC analysis, Bode, Transient, SPICE
- P-channel FET, ผลอุณหภูมิ, Early effect / channel-length modulation
- e-MOSFET Self-Bias (ใบงานระบุว่า not typical — ไม่บังคับ)
- ระบบ login, ฐานข้อมูล, บันทึกประวัติ
- JavaScript interactivity (ดูข้อ 4 ทาง A)

**Anti-goals (ถือว่าล้มเหลวถ้าเกิด)**
- แสดง PASS/Saturation โดยไม่ตรวจ region
- ใช้สมการ Shockley กับ e-MOSFET หรือใช้ `VGS > 0` กับ JFET โดยไม่แจ้ง
- เอา Q จาก input ชุดเก่ามาแสดงหลัง submit ชุดใหม่ที่ error
- กราฟกับตารางตัวเลขไม่ตรงกัน

## 3. Constraints

- หน่วยทั้งระบบ `V / kΩ / mA` (และ `K` เป็น `mA/V²`) — `mA × kΩ = V` ไม่มีการแปลงหน่วย
- `VP = VGS(off) < 0`; `VT > 0`, `K > 0` สำหรับ e-MOSFET
- Web = Flask 3.1.3 (server-rendered, form POST, ไม่ใช้ JS) + matplotlib 3.11.2 (SVG)
- Python 3.15.2 · ไม่เพิ่ม dependency อื่นนอกจาก `flask`
- ทำงานต่อใน repo เดิม `jfet-analyzer` (clone จาก GitHub เป็น working copy)
- Agent ห้าม `git commit` / `git push` — นักศึกษาทำเองผ่าน GitHub Desktop

## 4. Approaches ที่พิจารณา

| ทาง | สรุป | ผล |
|---|---|---|
| **A (เลือก)** | Flask server-rendered: ฟอร์ม → POST → Python คำนวณ → HTML + SVG กราฟ/schematic | ใช้ solver Python ที่มีอยู่ต่อได้, มีแบบแผนจาก Lab 3–4, เสี่ยงน้อยสุดในเวลา 3 ชม. |
| B | Flask + JSON API + vanilla JS อัปเดตทันที | UX ดีสุด แต่ต้องเขียน JS วาดกราฟ/DOM เอง เสี่ยงเวลา |
| C | Static HTML + JS ล้วน | ทิ้ง solver Python และ test เดิม ขัดเจตนา "ต่อจาก repo Lab 5" |

**เลือก A** — ใบงานยอมรับ "กดคำนวณใหม่" และ ER-01 พิสูจน์ได้ด้วย form submit

## 5. โครงสร้างไฟล์ (ของใหม่ — ไม่แตะโมดูล Lab 05)

```
src/fet_device.py      # แบบจำลองอุปกรณ์ 3 ตระกูล: device_id(), conducting domain, transfer samples
src/fet_bias.py        # solver 9 กรณี: Q-point, node voltages, status, คำอธิบายสมการ
src/fet_validate.py    # ตรวจ input จากฟอร์ม (ต่อ device/bias) → dict พารามิเตอร์ หรือ error ไทย
src/fet_graphs.py      # matplotlib → SVG string: transfer×bias line, drain load line
src/schematic.py       # SVG schematic ต่อตาม (device, bias) พร้อมป้ายค่าพารามิเตอร์
src/webapp.py          # create_app(); routes GET / และ POST /
templates/lab06.html   # ฟอร์ม + ผลลัพธ์ + กราฟ + schematic
static/lab06.css       # การจัดหน้า
tests/test_fet_device.py
tests/test_fet_bias.py
tests/test_fet_validate.py
tests/test_fet_graphs.py
tests/test_schematic.py
tests/test_web.py
docs/lab06-validation.md  # หลักฐาน EE01–EE09 + equation/sensitivity/model-limit (นักศึกษาบันทึกจากรันจริง)
```

รัน: `python -m flask --app src.webapp run --debug` → เปิด `http://127.0.0.1:5000/`

## 6. Device Models (`src/fet_device.py`)

พารามิเตอร์อุปกรณ์เป็น dict:
- `jfet` / `dmos`: `{"idss_ma": float, "vp_v": float}`
- `emos`: `{"vt_v": float, "k_ma_per_v2": float}`

`device_id(device, params, vgs_v) -> float [mA]`
- **jfet**: `VP ≤ VGS ≤ 0` → `IDSS(1 − VGS/VP)²`; `VGS < VP` → `0.0` (Cutoff); `VGS > 0` → `ValueError` (นอกขอบเขต)
- **dmos**: `VGS ≥ VP` → `IDSS(1 − VGS/VP)²` **รวม VGS > 0**; `VGS < VP` → `0.0`
- **emos**: `VGS > VT` → `K(VGS − VT)²`; `VGS ≤ VT` → `0.0` (Cutoff)

`transfer_curve(device, params, vgs_min, vgs_max, n=121) -> list[(vgs, id)]`

## 7. Bias Solver (`src/fet_bias.py`)

`solve_q_point(device: str, bias: str, p: dict) -> dict`

`p` keys (ขึ้นกับ combo): `vdd_v, rd_kohm, rs_kohm, vg_v, r1_kohm, r2_kohm` + device params

คู่ (device, bias) ที่รองรับ = 9 กรณี:

| code | device | bias | VGS relation |
|---|---|---|---|
| EE01 | jfet | fixed | `VGS = VG` |
| EE02 | jfet | self | `VGS = −ID·RS` |
| EE03 | jfet | divider | `VG = VDD·R2/(R1+R2)`, `VGS = VG − ID·RS` |
| EE04 | dmos | fixed | `VGS = VG` (รับค่าบวกได้) |
| EE05 | dmos | self | `VGS = −ID·RS` |
| EE06 | dmos | divider | `VGS = VG − ID·RS` |
| EE07 | emos | fixed | `VGS = VG` |
| EE08 | emos | divider | `VGS = VG − ID·RS` |
| EE09 | emos | feedback | `VGS = VD = VDD − ID·RD` (Source grounded) |

**วิธีแก้ (uniform):**
- Fixed: `VGS = VG` → `ID = device_id(VGS)` (ไม่ต้องแก้สมการ)
- Self / Divider / Feedback: อุปกรณ์เป็น quadratic ใน VGS และ bias relation เป็นเส้นตรง
  `ID = m·VGS + q`
  - self: `m = −1/RS, q = 0`
  - divider: `m = −1/RS, q = VG/RS`
  - feedback: `m = −1/RD, q = VDD/RD`
  แทน `ID_device = m·VGS + q` → quadratic `A·VGS² + B·VGS + C = 0` → ราก 0–2 ราก
- **กรองรากทางฟิสิกส์:** เก็บเฉพาะรากที่ (ก) อยู่ใน conducting domain ของอุปกรณ์
  (`jfet: VP≤VGS≤0`, `dmos: VGS≥VP`, `emos: VGS>VT`) (ข) `ID = device_id(VGS) ≥ 0` และ
  ตรงกับ bias line (residual < 1e-9)
  - **ไม่ใช้ `VDS ≥ 0` เป็นเงื่อนไขกรองราก** — `VDS` เป็นผลจากโหลด ไม่ใช่เงื่อนไขของสมการอุปกรณ์/ไบอัส
  - ผลที่ได้จึงเหมือนกันทั้ง Fixed และ Quadratic: ถ้า `VDSQ` น้อยกว่า overdrive (รวม `VDSQ < 0`)
    → ยังคืน Q-point ตัวเลขจริงพร้อม `status = "Model not applicable"` + warning (เหมือน Lab 05 ที่ VDD=6)
- ถ้าไม่มีราก conducting แต่ cutoff สอดคล้อง (`VGS_off ≤ VP` สำหรับ jfet/dmos, `≤ VT` สำหรับ emos)
  → คืน Q แบบ `Cutoff`: `IDQ=0`, `VGSQ=VGS_off`, `VDSQ=VDD`, `VG=VGSQ` (divider/fixed) → `VD=VDD`, `VS=0`
- ถ้าไม่มีราก conducting และ cutoff ไม่สอดคล้อง → `status = "No physical root"` + warning (ไม่ใช่ error input)
  - ฟิลด์ตัวเลขทั้งหมด (`idq_ma, vgsq_v, vdsq_v, vg_v, vs_v, vd_v`) เป็น `None`
  - `equations = []` (ไม่แสดงตัวเลขที่ไม่มีอยู่จริง)
  - ตัวอย่างที่เข้าสถานะนี้ได้ตามปกติ: JFET divider ที่ `VG/RS > IDSS` (เส้น bias อยู่เหนือกราฟ transfer ตลอดช่วง conducting)

**Node voltages:** `VS = ID·RS` (0 ถ้าไม่มี RS) · `VG = VGS + VS` (ตรวจ: fixed `=VG`, self `=0`,
divider `=VDD·R2/(R1+R2)`, feedback `=VD`) · `VD = VDD − ID·RD` · `VDS = VD − VS`

**Region check (หลังได้ Q ที่ ID>0 — ใช้เหมือนกันทุกโหมด รวม Fixed):**
- overdrive = `VGSQ − VP` (jfet/dmos) หรือ `VGSQ − VT` (emos)
- `VDSQ ≥ overdrive` → `Saturation`
- ไม่อย่างนั้น (รวมกรณี `VDSQ < 0`) → `Model not applicable` + warning ระบุค่าที่เทียบ (เช่นเดียวกับ Lab 05)
- `Cutoff` และ `No physical root` ไม่ผ่าน region check (ไม่รายงานว่า Saturation)

**Return dict:** `device, bias, idq_ma, vgsq_v, vdsq_v, vg_v, vs_v, vd_v, status, warning (str|None), equations (list[str])`
- ฟิลด์ตัวเลขเป็น `float | None` — เป็น `None` ทั้งหมดเฉพาะเมื่อ `status == "No physical root"`
- `equations` = บรรทัดแสดงการแทนค่า เช่น `ID = IDSS(1 − VGS/VP)² = 8(1 − (−2)/(−4))² = 2.000 mA`,
  `VGS = −ID·RS = −2.000×1.000 = −2.000 V`, `VDS = 15 − 2.000×(2+1) = 9.000 V`

## 8. Validation (`src/fet_validate.py`)

`parse_case(device, bias, form) -> dict`

- `device ∈ {jfet, dmos, emos}`, `bias` ต้องเป็นคู่ที่รองรับ (ไม่รู้จัก → error ไทย)
- ตัวเลขทุกช่อง: parse float ไม่ได้/ว่าง → error ไทย
- `vdd_v > 0`, `rd_kohm > 0`
- `jfet/dmos`: `idss_ma > 0`, `vp_v < 0`
- `emos`: `vt_v > 0`, `k_ma_per_v2 > 0`
- `fixed`: ต้องมี `vg_v`; ถ้า `jfet` และ `vg_v > 0` → error "JFET N-channel รับ VGS บวกไม่ได้"
- `self`: `rs_kohm > 0`
- `divider`: `r1_kohm > 0`, `r2_kohm > 0`, `rs_kohm > 0`
- `feedback`: ใช้แค่ `rd_kohm` (RG ไม่มีผล DC)
- ช่องที่ไม่เกี่ยวกับ combo ถูก ignore (ไม่ error)

## 9. Graphs (`src/fet_graphs.py`) — คืน SVG string

1. `transfer_bias_svg(device, params, p, q: dict | None) -> str`
   - แกน `VGS (V)` × `ID (mA)`
   - Device transfer curve: jfet ช่วง `[VP, 0]`; dmos `[VP, max(0, VGSQ)+1]`; emos `[0, max(VT, VGSQ)+1]`
     (ถ้า `q is None` หรือ `vgsq_v is None` → dmos `[VP, 1]`, emos `[0, VT+1]`)
   - Bias line: fixed = เส้นตั้งที่ `VGS=VG`; อื่น ๆ = `ID = m·VGS + q` (clip ตาม ylim)
   - จุด Q `(VGSQ, IDQ)` + เส้นประ + label; ถ้า Cutoff/Q อยู่นอก conducting domain ยัง plot จุดตามค่าจริง
   - `q is None` หรือ `q["vgsq_v"] is None` → วาดแค่เส้นอุปกรณ์ + เส้น bias **ไม่วาด marker/label Q** (รองรับ `No physical root`)
2. `load_line_svg(vdd_v, rd_kohm, rs_kohm, q: dict | None) -> str`
   - แกน `VDS (V)` × `ID (mA)`; เส้น `VDS = VDD − ID·(RD+RS)` จาก `(0, VDD/(RD+RS))` ถึง `(VDD, 0)`
   - จุด Q `(VDSQ, IDQ)` + label; `q is None` หรือ `q["vdsq_v"] is None` → วาดแค่เส้นโหลด ไม่มี marker Q

ทั้งสอง embed inline ใน HTML ผ่าน `{{ svg | safe }}`

## 10. Schematic (`src/schematic.py`)

`bias_schematic_svg(device, bias, p) -> str`
- Symbol แยกชัด:
  - **JFET**: ช่องนำเส้นทึบ + ลูกศร Gate ชี้เข้า (N-channel)
  - **d-MOSFET**: Gate มีช่องว่างฉนวน + ช่องนำเส้นทึบ + ลูกศรชี้เข้า (N-channel)
  - **e-MOSFET**: Gate มีช่องว่างฉนวน + ช่องนำเส้นประ (3 ขีด) + ลูกศรชี้เข้า
- ต่อ R ตามวงจร: fixed (VG ต่อ gate), self (RG gate–GND, RS source–GND), divider (R1 VDD–gate, R2 gate–GND, RS source–GND), feedback (RD drain, RG drain–gate)
- ป้ายชื่ออุปกรณ์ + ค่าปัจจุบัน (เช่น `RD = 2.000 kΩ`)

## 11. Web App (`src/webapp.py`, `templates/lab06.html`, `static/lab06.css`)

Routes:
- `GET /` — แสดงฟอร์มเท่านั้น (ไม่คำนวณ/ไม่แสดงผลลัพธ์) query: `case`, `device`, `bias`
  - **ลำดับความสำคัญ:** `case` มาก่อน `device`/`bias`
    1. ถ้ามี `case` (ต้องเป็น `EE01`–`EE09`): ใช้ device, bias และค่าอ้างอิงของ case นั้น (ไม่สนใจ `device`/`bias` ที่ส่งมาด้วย); `case` ไม่รู้จัก → error banner ภาษาไทย + ฟอร์ม default `jfet/self` (HTTP 200, ไม่มีผลลัพธ์)
    2. ไม่มี `case`: `device` default = `jfet`; ถ้า device ไม่รู้จัก → error + ฟอร์ม default `jfet/self`
       - `bias` ที่ไม่ส่งมา → ใช้ default ต่อ device: `jfet → self`, `dmos → self`, `emos → fixed`
       - คู่ (device, bias) ไม่รองรับ เช่น `emos/self` → error banner ภาษาไทย + ฟอร์ม default bias ของ device นั้น (`emos → fixed`)
  - ฟอร์มที่แสดงด้วย `device/bias` ตรง ๆ (ไม่มี `case`) ใช้ค่าอ้างอิงเริ่มต้นของคู่นั้น: `jfet/fixed=EE01`, `jfet/self=EE02`, `jfet/divider=EE03`, `dmos/fixed=EE04`, `dmos/self=EE05`, `dmos/divider=EE06`, `emos/fixed=EE07`, `emos/divider=EE08`, `emos/feedback=EE09`
  - แสดงเฉพาะช่องของ (device, bias) ปัจจุบัน + ลิงก์เปลี่ยนชนิด FET/วงจร (GET, ไม่ใช้ JS) — ลิงก์โหมดส่งทั้ง `device` และ `bias` ที่รองรับเสมอ; ลิงก์ทางลัดส่ง `/?case=EE0x` อย่างเดียว
- `POST /` — รับฟอร์ม (hidden `device`, `bias`) → `parse_case` → `solve_q_point` → สร้างผล + 2 กราฟ + schematic
  - validation error → แสดง error ไทย **ไม่มี** result/graph/schematic (กันผลค้าง)
  - สำเร็จ (`Saturation` / `Cutoff` / `Model not applicable`) → section ผลลัพธ์ (ตารางค่ามีหน่วย, Status badge, warning ถ้ามี, `equations`) + กราฟ 2 รูป + schematic
  - สำเร็จแต่ `No physical root` → แสดง Status badge + warning ไทย, ตารางตัวเลขแสดง `—` (ไม่แสดงตัวเลข) เพราะฟิลด์เป็น `None`, **ไม่แสดง Saturation/ตัวเลข Q**, ยังแสดง schematic + กราฟ 2 รูปที่ไม่มี marker Q (ฟังก์ชันกราฟรับ `q=None`); HTTP 200 และไม่ใช่ validation error

**ค่าอ้างอิง predefined cases** (ใน `webapp.py` เป็น dict):

| case | device | bias | ค่า |
|---|---|---|---|
| EE01 | jfet | fixed | VDD=15, RD=2, IDSS=8, VP=−4, VG=−2 (เลือกเอง) |
| EE02 | jfet | self | VDD=15, RD=2, RS=1, IDSS=8, VP=−4 |
| EE03 | jfet | divider | VDD=15, RD=1, RS=1, IDSS=8, VP=−4, R1=400, R2=100 |
| EE04 | dmos | fixed | VDD=15, RD=0.5, IDSS=8, VP=−4, VG=+1 |
| EE05 | dmos | self | VDD=15, RD=2, RS=1, IDSS=8, VP=−4 (เลือกเอง) |
| EE06 | dmos | divider | VDD=15, RD=0.5, RS=0.2, IDSS=8, VP=−4, R1=400, R2=100 |
| EE07 | emos | fixed | VDD=15, RD=2, VT=2, K=1, VG=+4 |
| EE08 | emos | divider | VDD=15, RD=2, RS=0.5, VT=2, K=0.5, R1=200, R2=100 |
| EE09 | emos | feedback | VDD=12, RD=2, VT=2, K=1 |

## 12. Testing / Evidence

- Unit tests ใหม่ทุกโมดูล (hand-computed expected จากสมการ): `test_fet_device.py`, `test_fet_bias.py`
  (EE01–EE09 + cutoff + model-limit + negative-VDS → `Model not applicable` ทั้ง fixed และ quadratic +
  no-physical-root fields `None` + jfet VG>0 error + physical root EE03/EE06/EE08/EE09),
  `test_fet_validate.py`, `test_fet_graphs.py` (SVG มี label/หน่วย/จุด Q + `q=None` ไม่ crash/ไม่มี marker),
  `test_schematic.py`,
  `test_web.py` (Flask test client: GET precedence ของ `case`/`device`/`bias` + invalid query error +
  POST EE01–EE09 + error ไม่มีผลค้าง + `No physical root` ไม่แสดงตัวเลข/Saturation)
- test เดิม 24 cases ต้องผ่านครบ
- `docs/lab06-validation.md` — Coverage EE01–EE09, Equation Consistency ≥3 ตระกูล,
  Graphical Q-point, Sensitivity (เปลี่ยน RS/VG/VT), Model Limits (Cutoff + region fail) — บันทึกจากรันจริง

## 13. สิ่งที่ตัดสินใจไว้แล้ว (ไม่ต้องถามซ้ำ)

- หน่วย `V/kΩ/mA`, `K` = `mA/V²`
- ไม่ใช้ JS; เปลี่ยนชนิด/วงจรด้วย GET link
- รากทางฟิสิกส์คัดด้วย conducting domain + consistency (ไม่เลือกตามดัชนีราก)
- **ไม่กรองด้วย `VDS ≥ 0`:** `VDS` เป็นผลจากโหลด; `VDSQ` ต่ำกว่า overdrive (รวมติดลบ) → `Model not applicable` + warning เหมือน Lab 05 ทั้ง fixed และ quadratic
- Q ที่ไม่ผ่าน region ยังแสดงตัวเลขพร้อม warning (ไม่ซ่อน) เหมือน Lab 05
- **`No physical root`:** numeric fields เป็น `None`, `equations=[]`, หน้าเว็บแสดง `—` + warning และกราฟที่ไม่มี marker Q
- **GET precedence:** `case` มาก่อน `device`/`bias`; default bias ต่อ device `jfet:self`, `dmos:self`, `emos:fixed`; query ไม่รู้จัก/คู่ไม่รองรับ → error banner + fallback (ไม่ 500)
- ปุ่ม EE01–EE09 prefill ค่าตามตาราง — EE01, EE05 เลือกค่าที่ทำให้ได้ Q ปกติ
  (ลิงก์โหมดที่ไม่มี `case` ใช้ค่าอ้างอิงของ EE ของคู่นั้นเป็นค่าเริ่มต้น)

## 14. สิ่งที่เหลือให้ผู้สร้างตัดสินใจ

- รายละเอียด layout/CSS ของหน้า
- จำนวน/ตำแหน่งป้ายใน schematic SVG
- วิธีเขียน test ของ SVG (ตรวจ substring ที่จำเป็น)
