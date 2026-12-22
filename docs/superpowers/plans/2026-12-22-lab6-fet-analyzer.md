# Lab 06 — FET Bias & Q-Point Analyzer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. **ห้าม agent รัน `git commit` / `git push`** — เจ้าของโปรเจกต์ commit เองผ่าน GitHub Desktop.

**Goal:** ต่อยอด `jfet-analyzer` เป็น Flask Web App วิเคราะห์ DC Bias ของ N-channel FET 3 ตระกูล × 9 วงจร EE01–EE09 พร้อม Q-point, node voltages, status, กราฟ 2 รูปเป็น SVG และ schematic

**Architecture:** แยกโมดูลล้วน (device model, bias solver, validation, graphs, schematic) ออกจาก Flask route; template แสดงผลจาก backend เท่านั้น; ไม่ใช้ JavaScript; ไม่แตะโมดูล Lab 05

**Tech Stack:** Python 3.15.2, Flask 3.1.3, matplotlib 3.11.2, unittest

**Spec:** `docs/superpowers/specs/2026-12-22-lab6-fet-analyzer-design.md`

## Global Constraints

- หน่วย `V / kΩ / mA`, `K` เป็น `mA/V²`; `mA × kΩ = V`
- ห้ามแก้/ทำให้ tests เดิม 24 cases พัง
- Error ต้องเป็นข้อความไทยอ่านรู้เรื่อง, ห้ามหน้าเว็บล้ม, error ต้องไม่มี result/graph/schematic ค้าง
- `No physical root`: numeric fields เป็น `None`, `equations=[]`, หน้าเว็บแสดง `—` + warning, กราฟไม่มี marker Q
- `VDS < overdrive` (รวม `VDS < 0`) → `Model not applicable` + warning `UNRELIABLE` ทั้ง fixed และ quadratic
- Agent ห้าม `git commit` / `git push`
- รัน test บน Windows ด้วย `cmd /c ".venv\Scripts\python.exe -m unittest discover -s tests -v 2>&1"`

## Review Focus

- ฟอร์มเปลี่ยน device/bias ผ่าน GET แล้วต้องแสดงเฉพาะช่องของโหมดนั้นและไม่แสดงผลค้าง
- ค่าที่ไม่ใช่ตัวเลข/ติดลบผิดเงื่อนไขในช่องที่ใช้ ต้องได้ error ไทย ไม่ใช่ 500
- ราก quadratic ต้องเลือกรากใน conducting domain เท่านั้น (โดยเฉพาะ EE03/EE06/EE08/EE09)
- กราฟต้องมีหน่วยและ marker Q ตรงกับผลตัวเลข; `q=None` ต้องไม่ crash
- JFET ต้องแยกสัญลักษณ์จาก d-MOSFET/e-MOSFET และ Feedback ต้องไม่ถูกวาดเป็น Self-Bias

---

### Task 1: Device Models (`src/fet_device.py`)

**Files:** Create `src/fet_device.py`, `tests/test_fet_device.py`

**Interfaces:**
- `device_id(device: str, params: dict, vgs_v: float) -> float`
- `is_conducting(device: str, params: dict, vgs_v: float) -> bool`
- `transfer_curve(device: str, params: dict, vgs_min: float, vgs_max: float, n: int = 121) -> list[tuple[float, float]]`
- `threshold_v(device: str, params: dict) -> float` (VP สำหรับ jfet/dmos, VT สำหรับ emos)

- [ ] เขียน test: jfet `IDSS=8, VP=-4`: VGS=0→8, -2→2, -4→0, -5→0, +1→`ValueError`; dmos VGS=+1→12.5; emos `VT=2,K=1`: VGS=4→4, VGS=2→0, VGS=1→0; `transfer_curve` 121 จุดและปลายทางถูกต้อง
- [ ] รัน test ให้ FAIL ก่อน (ยังไม่มีโมดูล)
- [ ] implement `src/fet_device.py` ตามสูตรใน spec ข้อ 6
- [ ] รัน `cmd /c ".venv\Scripts\python.exe -m unittest tests.test_fet_device -v 2>&1"` → PASS

### Task 2: Bias Solver (`src/fet_bias.py`)

**Files:** Create `src/fet_bias.py`, `tests/test_fet_bias.py`

**Interfaces:**
- `solve_q_point(device: str, bias: str, p: dict) -> dict`
- return keys: `device, bias, idq_ma, vgsq_v, vdsq_v, vg_v, vs_v, vd_v, status, warning, equations`
- `status ∈ {"Saturation", "Cutoff", "Model not applicable", "No physical root"}`

- [ ] เขียน test ค่ามือ EE01–EE09:
  - EE01 jfet fixed `VDD=15,RD=2,IDSS=8,VP=-4,VG=-2` → ID=2, VGS=-2, VDS=11
  - EE02 jfet self `15/2/1/8/-4` → ID=2, VGS=-2, VDS=9, VG=0, VS=2, VD=11
  - EE03 jfet divider `15/RD=1/RS=1/IDSS=8/VP=-4/R1=400/R2=100` → VG=3, ID≈4.12702, VGS≈-1.12702, VDS≈6.746, VS≈4.127, VD≈10.873
  - EE04 dmos fixed `15/RD=0.5/IDSS=8/VP=-4/VG=1` → VGS=1, ID=12.5, VDS=8.75
  - EE05 dmos self `15/2/1/8/-4` → เหมือน EE02
  - EE06 dmos divider `15/RD=0.5/RS=0.2/IDSS=8/VP=-4/R1=400/R2=100` → VG=3, VGS≈0.74679, ID≈11.26605, VDS≈7.11376, VS≈2.25321, VD≈9.36697
  - EE07 emos fixed `15/RD=2/VT=2/K=1/VG=4` → VGS=4, ID=4, VDS=7
  - EE08 emos divider `15/RD=2/RS=0.5/VT=2/K=0.5/R1=200/R2=100` → VG=5, VGS=4, ID=2, VDS=10, VS=1, VD=11
  - EE09 emos feedback `VDD=12,RD=2,VT=2,K=1` → VGS=4, ID=4, VDS=4, VG=VD=4
- [ ] เขียน test model limits: fixed JFET VGS<VP → `Cutoff` ID=0 VDS=VDD; emos VGS<VT → `Cutoff`; emos divider VG≤VT → `Cutoff`; JFET self VDD=6 → `Model not applicable` + warning `UNRELIABLE`; negative VDS fixed → `Model not applicable`; JFET divider `R1=100,R2=400,RS=1,IDSS=8,VP=-4` → `No physical root` + numeric fields `None` + `equations=[]`
- [ ] รัน test ให้ FAIL
- [ ] implement quadratic root filter (conducting domain + residual bias line + ID>0; ไม่กรอง VDS), cutoff fallback, node voltages, region check (`VDSQ ≥ overdrive` → Saturation), equations ภาษาไทย/สัญลักษณ์พร้อมหน่วย
- [ ] รัน `tests.test_fet_bias` → PASS

### Task 3: Validation (`src/fet_validate.py`)

**Files:** Create `src/fet_validate.py`, `tests/test_fet_validate.py`

**Interfaces:**
- `parse_case(device: str, bias: str, form: dict) -> dict`
- constants: `DEVICES`, `BIASES_BY_DEVICE`, `DEFAULT_BIAS`, `SUPPORTED_COMBOS`
- ใช้ `ValidationError` จาก `src.validate`

- [ ] เขียน test: parse EE01–EE09 สำเร็จและคีย์ถูกต้อง; device/bias ไม่รองรับ → `ValidationError`; blank/ข้อความ/nan/inf → error ไทย; `vdd<=0`, `rd<=0`, `idss<=0`, `vp>=0`, `vt<=0`, `k<=0`, `rs<=0` (self/divider), `r1/r2<=0` (divider), jfet fixed `vg>0` → error; dmos fixed `vg>0` ผ่าน; ช่องที่ไม่เกี่ยวถูก ignore (เช่นส่ง `rs=abc` มาใน fixed); fixed/feedback ได้ `rs_kohm=0.0`
- [ ] รัน test ให้ FAIL
- [ ] implement `src/fet_validate.py` รองรับทั้งชื่อคีย์เต็ม (`vdd_v`, `rd_kohm`, ...) และชื่อสั้น (`vdd`, `rd`, ...) ใน form
- [ ] รัน `tests.test_fet_validate` → PASS

### Task 4: Graphs (`src/fet_graphs.py`)

**Files:** Create `src/fet_graphs.py`, `tests/test_fet_graphs.py`

**Interfaces:**
- `transfer_bias_svg(device: str, params: dict, p: dict, q: dict | None = None) -> str`
- `load_line_svg(vdd_v: float, rd_kohm: float, rs_kohm: float, q: dict | None = None) -> str`
- คืน inline `<svg ...>` (ไม่มี XML prolog)

- [ ] เขียน test: `<svg` + แกน `VGS (V)` / `ID (mA)` / `VDS (V)`; มี `Q (` และค่าที่คำนวณ (เช่น 2.000, -2.000, 9.000); `q=None` ยังคืน SVG และไม่มี `Q-point`; Cutoff/Model not applicable ยังมี marker; load line มี `VDS = VDD`? (ตรวจข้อความ label ที่กำหนด)
- [ ] รัน test ให้ FAIL
- [ ] implement ด้วย matplotlib `Figure` + `FigureCanvasSVG` ตาม spec ข้อ 9; `q=None` → ไม่วาด marker/label Q; รองรับ VDSQ ติดลบโดยขยาย xlim
- [ ] รัน `tests.test_fet_graphs` → PASS

### Task 5: Schematic (`src/schematic.py`)

**Files:** Create `src/schematic.py`, `tests/test_schematic.py`

**Interfaces:**
- `bias_schematic_svg(device: str, bias: str, p: dict) -> str`

- [ ] เขียน test: root `<svg` มี `data-device` / `data-bias`; jfet/dmos/emos ให้ `data-symbol` ต่างกันและมีป้าย `N-channel` ถูกชนิด; fixed มี `VG =`, self มี `RS =` + `RG`, divider มี `R1 =` + `R2 =` + `RS =`, feedback มี `RG (drain-gate` และไม่มี `RS =`; ค่าที่ส่งปรากฏ เช่น `RD = 2.000 kΩ`
- [ ] รัน test ให้ FAIL
- [ ] implement SVG schematic ตาม spec ข้อ 10: สัญลักษณ์ JFET (channel ทึบ, gate ชน), d-MOSFET (gate มีช่องว่าง, channel ทึบ), e-MOSFET (gate มีช่องว่าง, channel เส้นประ) + ต่อ R ตาม bias
- [ ] รัน `tests.test_schematic` → PASS

### Task 6: Flask Web App (`src/webapp.py`, `templates/lab06.html`, `static/lab06.css`)

**Files:** Create `src/webapp.py`, `templates/lab06.html`, `static/lab06.css`, `tests/test_web.py`; Modify `requirements.txt` (เพิ่ม `flask>=3.0`)

**Interfaces:**
- `create_app() -> Flask`
- `CASES: dict[str, dict]` (EE01–EE09, device/bias/values เป็น string)
- `GET /` query precedence ตาม spec ข้อ 11
- `POST /` form fields: hidden `device`, `bias` + numeric fields ตาม combo

- [ ] เขียน test Flask test client:
  - `GET /` 200, mode jfet/self, มี `name="rs_kohm"`, ไม่มี `name="r1_kohm"`, ไม่มี `<script`
  - `GET /?device=emos` → emos/fixed, มี `vt_v`/`k_ma_per_v2`/`vg_v`, ไม่มี `rs_kohm`
  - `GET /?device=emos&bias=self` → 200 + error ไทย + fallback emos/fixed, ไม่มี result
  - `GET /?case=EE03` → prefill ค่า divider (R1=400), `GET /?case=EE09` → feedback (VDD=12, no `rs_kohm`), `GET /?case=EE99` → error ไทย no result
  - `GET /?case=EE03&device=emos&bias=fixed` → case ชนะ (jfet/divider)
  - `POST /` EE01–EE09 ทั้ง 9 เคส → 200, ค่า Q 3 ตำแหน่งตรง, `Saturation`, node voltages, `<svg` อย่างน้อย 3 จุด (2 กราฟ + schematic), ไม่มี `<script`
  - `POST /` error (blank/ข้อความ/jfet vg>0) → error ไทย, `id="result"` ไม่มี, `<svg` ไม่มี
  - `POST /` no physical root (jfet divider R1=100,R2=400,RS=1,IDSS=8,VP=-4,VDD=15,RD=1) → 200, `No physical root`, warning, `—`, ไม่มี `Saturation`, ยังมี `<svg`, ไม่มี `Q-point`
- [ ] รัน test ให้ FAIL
- [ ] implement `src/webapp.py`: `create_app`, `CASES`, GET resolver ตาม precedence, POST validation/solve/graphs/schematic, Jinja filter `fmt3` (None→`—`, กัน `-0.000`), error → `result=None, graphs=None, schematic_svg=None`
- [ ] implement `templates/lab06.html`: ฟอร์ม SSR ล้วน (ไม่ใช้ JS), field ตาม mode, ปุ่ม/link เปลี่ยน device/bias/case เป็น GET, แสดงผลตารางมีหน่วย, status badge, warning, equations, กราฟ, schematic
- [ ] implement `static/lab06.css` จัดหน้าให้อ่านง่าย responsive
- [ ] รัน `tests.test_web` → PASS

### Task 7: Full Verification + Evidence

**Files:** Modify `README.md` (เพิ่มวิธีรัน Lab 06/requirements), Create `docs/lab06-validation.md`

- [ ] รัน test ทั้งหมด `cmd /c ".venv\Scripts\python.exe -m unittest discover -s tests -v 2>&1"` → 24 เดิม + ใหม่ทั้งหมด PASS
- [ ] รัน Flask server จริงและทดสอบด้วย browser/HTTP ว่า `GET /` แสดงฟอร์ม, `GET /?case=EE03` แสดงค่า prefill, `POST` แสดงผล+กราฟ+schematic (บันทึกหลักฐานตาม spec)
- [ ] รัน solver จริงกับ EE01–EE09, sensitivity (เปลี่ยน RS/VG/VT), model limits (Cutoff + region fail + no physical root) แล้วบันทึก Expected (คำนวณมือ) vs Observed (รันจริง) ลง `docs/lab06-validation.md` ตาม ER-06
- [ ] ตรวจ `git status` / `git diff --stat` (อ่านเท่านั้น) และรายงานไฟล์ที่เปลี่ยนแปลง; **ไม่ commit/push**
