# Lab 06 — Engineering Validation (FET Bias & Q-Point Analyzer)

เอกสารนี้บันทึกหลักฐานการตรวจสอบ Web App Lab 06 ตาม ER-01 ถึง ER-06 โดยแยก
**Expected (คำนวณมือก่อนรัน)** ออกจาก **Observed (รันจริงจาก solver/เว็บ/เบราว์เซอร์)**
ไม่ใช่การนำค่าจากโปรแกรมไปใส่เป็นคำตอบอ้างอิง

- วันที่ตรวจ: 22 ธันวาคม 2569
- สภาพแวดล้อม: Windows, Python 3.15.2, Flask 3.1.3, matplotlib 3.11.2
- หน่วยทั้งหมด: `V`, `kΩ`, `mA`, `K` เป็น `mA/V²` (`mA × kΩ = V`)
- คำสั่งรัน test:

```powershell
cmd /c ".venv\Scripts\python.exe -m unittest discover -s tests -v 2>&1"
```

ผลรันล่าสุด: **Ran 86 tests — OK** (24 tests เดิมของ Lab 05 + 62 tests ใหม่ของ Lab 06)

- คำสั่งรันเว็บจริงที่ใช้ตรวจ:

```powershell
.venv\Scripts\python.exe -m flask --app src.webapp run --host 127.0.0.1 --port 5055
```

จากนั้นเปิด `http://127.0.0.1:5055/` ด้วย browser จริง และตรวจ console errors = `[]`

---

## 1. Coverage — EE01 ถึง EE09 (Expected คำนวณมือ vs Observed รันจริง)

ค่าที่คาดหวังทั้งหมดคำนวณมือจากสมการอุปกรณ์และสมการ KVL/KCL ของวงจรก่อนนำไปเทียบกับผลรันจริง

| Case | Device / Bias | Expected IDQ / VGSQ / VDSQ (คำนวณมือ) | Expected VG / VS / VD | Observed จาก solver (รันจริง) | สถานะ |
|---|---|---|---|---|---|
| EE01 | JFET Fixed | 2.000 mA / −2.000 V / 11.000 V | −2.000 / 0.000 / 11.000 V | IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 11.000 V; VG = −2.000, VS = 0.000, VD = 11.000 V | Saturation |
| EE02 | JFET Self-Bias | 2.000 mA / −2.000 V / 9.000 V | 0.000 / 2.000 / 11.000 V | IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 9.000 V; VG = 0.000, VS = 2.000, VD = 11.000 V | Saturation |
| EE03 | JFET Voltage Divider | 4.127017 mA / −1.127017 V / 6.745967 V | 3.000 / 4.127017 / 10.872983 V | IDQ = 4.127017 mA, VGSQ = −1.127017 V, VDSQ = 6.745967 V; VG = 3.000, VS = 4.127017, VD = 10.872983 V | Saturation |
| EE04 | d-MOSFET Fixed | 12.500 mA / 1.000 V / 8.750 V | 1.000 / 0.000 / 8.750 V | IDQ = 12.500 mA, VGSQ = 1.000 V, VDSQ = 8.750 V; VG = 1.000, VS = 0.000, VD = 8.750 V | Saturation |
| EE05 | d-MOSFET Self-Bias | 2.000 mA / −2.000 V / 9.000 V | 0.000 / 2.000 / 11.000 V | IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 9.000 V; VG = 0.000, VS = 2.000, VD = 11.000 V | Saturation |
| EE06 | d-MOSFET Voltage Divider | 11.266028 mA / 0.746794 V / 7.113780 V | 3.000 / 2.253206 / 9.366986 V | IDQ = 11.266028 mA, VGSQ = 0.746794 V, VDSQ = 7.113780 V; VG = 3.000, VS = 2.253206, VD = 9.366986 V | Saturation |
| EE07 | e-MOSFET Fixed | 4.000 mA / 4.000 V / 7.000 V | 4.000 / 0.000 / 7.000 V | IDQ = 4.000 mA, VGSQ = 4.000 V, VDSQ = 7.000 V; VG = 4.000, VS = 0.000, VD = 7.000 V | Saturation |
| EE08 | e-MOSFET Voltage Divider | 2.000 mA / 4.000 V / 10.000 V | 5.000 / 1.000 / 11.000 V | IDQ = 2.000 mA, VGSQ = 4.000 V, VDSQ = 10.000 V; VG = 5.000, VS = 1.000, VD = 11.000 V | Saturation |
| EE09 | e-MOSFET Drain-to-Gate Feedback | 4.000 mA / 4.000 V / 4.000 V | 4.000 / 0.000 / 4.000 V | IDQ = 4.000 mA, VGSQ = 4.000 V, VDSQ = 4.000 V; VG = 4.000, VS = 0.000, VD = 4.000 V | Saturation |

ทุกกรณี Observed ตรงกับ Expected (ผลต่างอยู่ในระดับ floating-point < `1e-12`)
และผ่านหน้าเว็บจริง (POST ฟอร์มผ่านปุ่ม `คำนวณ Q-Point`) โดยหน้าเว็บแสดง `<svg>` 3 ชิ้น
(Transfer/Bias, Drain Load Line, Schematic), ตาราง Q-point, Node Voltages และสถานะ `Saturation`

### วิธีคำนวณมือรายกรณี (Expected)

- **EE01 (JFET Fixed):** `VGS = VG = −2 V` → `ID = 8(1 − (−2)/(−4))² = 2.000 mA`
  → `VD = 15 − 2×2 = 11 V`, `VS = 0`, `VDS = 11 V`; overdrive `VGS − VP = 2 V`, `11 ≥ 2` → Saturation
- **EE02 (JFET Self-Bias):** `VGS = −ID·1` → `ID = 8(1 − ID/4)²` ได้ราก `ID = 2` หรือ `8 mA`
  ราก `ID = 8 mA` ให้ `VGS = −8 V < VP = −4 V` จึงไม่อยู่ใน conducting domain และถูกตัดทิ้ง
  → `IDQ = 2.000 mA`, `VGSQ = −2.000 V`, `VDS = 15 − 2×(2+1) = 9.000 V`
- **EE03 (JFET Divider):** `VG = 15×100/(400+100) = 3.000 V`; `VGS = 3 − ID`
  → `ID = 8(1 − (3−ID)/(−4))² = 0.5(7−ID)²` → `ID² − 16ID + 49 = 0`
  → `ID = 8 ± √15 = 4.127017` หรือ `11.872983 mA`; รากหลังให้ `VGS = −8.872983 V < −4 V` ตัดทิ้ง
  → `IDQ = 4.127017 mA`, `VGSQ = −1.127017 V`, `VDS = 15 − 4.127017×2 = 6.745967 V`
- **EE04 (d-MOSFET Fixed):** `VGS = +1 V` (d-MOSFET รับ VGS บวกได้) → `ID = 8(1 − 1/(−4))² = 12.500 mA`
  → `VD = 15 − 12.5×0.5 = 8.750 V`; overdrive `1 − (−4) = 5 V`, `8.750 ≥ 5` → Saturation
- **EE05 (d-MOSFET Self-Bias):** สมการเดียวกับ EE02 (`VGS = −ID·1`, `ID = 8(1 − ID/4)²`)
  → `IDQ = 2.000 mA`, `VGSQ = −2.000 V`, `VDSQ = 9.000 V`
- **EE06 (d-MOSFET Divider):** `VG = 3.000 V`; `VGS = 3 − 0.2ID`
  → `ID = 8(1 − VGS/(−4))² = 0.5(4+VGS)² = 0.5(7−0.2ID)²`
  → `ID² − 120ID + 1225 = 0` → `ID = 60 ± √2375 = 11.266028` หรือ `108.733972 mA`;
  รากหลังให้ `VGS = −18.747 V < VP` ตัดทิ้ง → `VGSQ = 0.746794 V`,
  `VDS = 15 − 11.266028×(0.5+0.2) = 7.113780 V`; overdrive `4.746794 V`, `7.114 ≥ 4.747`
- **EE07 (e-MOSFET Fixed):** `VGS = 4 V > VT = 2 V` → `ID = 1(4−2)² = 4.000 mA`
  → `VD = 15 − 4×2 = 7.000 V`; overdrive `4−2 = 2 V`, `7 ≥ 2` → Saturation
- **EE08 (e-MOSFET Divider):** `VG = 15×100/(200+100) = 5.000 V`; `VGS = 5 − 0.5ID`
  → `ID = 0.5(3−0.5ID)²` → `ID² − 20ID + 36 = 0` → `ID = 2` หรือ `18 mA`;
  ราก `18 mA` ให้ `VGS = −4 V ≤ VT` ตัดทิ้ง → `IDQ = 2.000 mA`, `VGSQ = 4.000 V`,
  `VDS = 15 − 2×(2+0.5) = 10.000 V`; overdrive `2 V`, `10 ≥ 2`
- **EE09 (e-MOSFET Feedback):** `VGS = VD = 12 − 2ID` → `ID = (10−2ID)²`
  → `4ID² − 41ID + 100 = 0` → `ID = 4` หรือ `6.25 mA`; ราก `6.25 mA` ให้ `VGS = −0.5 V ≤ VT` ตัดทิ้ง
  → `IDQ = 4.000 mA`, `VGSQ = 4.000 V`, `VD = VG = VGSQ = 4.000 V`, `VDS = 4.000 V`
  (overdrive `2 V`, `4 ≥ 2`)

---

## 2. Equation Consistency — อย่างน้อย 3 ตระกูล

ตรวจโดยนำค่า `VGSQ`, `IDQ`, `VDSQ` จาก solver ไปแทนกลับในสมการอุปกรณ์และสมการวงจร
(สคริปต์ตรวจจริงคำนวณ `model_id_at_q_ma` แล้วเทียบ `model_id − IDQ`)

| ตระกูล | Case | ตรวจสมการอุปกรณ์ที่ Q | ตรวจสมการ Bias/KVL ที่ Q | Residual `ID_model − IDQ` |
|---|---|---|---|---|
| JFET | EE02 Self-Bias | `8(1 − (−2)/(−4))² = 2.000 mA` | `−ID·RS = −2×1 = −2.000 V = VGSQ`; `VDS = 15 − 2×(2+1) = 9.000 V` | `0.0 mA` |
| JFET | EE03 Divider | `4.127017 = 8(1 − (−1.127017)/(−4))²` | `VG = 3.000 V`; `VG − ID·RS = 3 − 4.127017×1 = −1.127017 V = VGSQ`; `VDS = 6.745967 V` | `8.88e-16 mA` |
| d-MOSFET | EE06 Divider | `11.266028 = 8(1 − 0.746794/(−4))²` | `VG − ID·RS = 3 − 11.266028×0.2 = 0.746794 V = VGSQ`; `VDS = 15 − 11.266028×0.7 = 7.113780 V` | `−7.11e-15 mA` |
| e-MOSFET | EE09 Feedback | `1(4.000 − 2.000)² = 4.000 mA` | `VGS = VD = 12 − 4×2 = 4.000 V`; `VDS = VD − VS = 4 − 0 = 4.000 V` | `0.0 mA` |

**การตีความทางอิเล็กทรอนิกส์:** residual เป็นศูนย์/ระดับ `1e-15 mA` หมายความว่าค่า Q-point
ที่รายงานเป็นจุดตัดร่วมของสมการอุปกรณ์ (`ID–VGS`) และสมการวงจร (`bias line`/KVL) จริง
ไม่ใช่ค่าที่คำนวณแยกกันแล้วไม่สอดคล้องกัน — เช่น EE06 d-MOSFET ทำงานที่ `VGSQ = +0.747 V`
ซึ่งเป็นค่าบวกได้เพราะเป็น depletion-mode และมี source resistor `RS = 0.2 kΩ` ป้อนกลับลบ
ทำให้สมการ Shockley กับเส้นไบอัสตัดกันที่ราก physical root เดียว (รากอีกตัวอยู่นอก conducting domain)

---

## 3. Graphical Q-point Consistency

- กราฟ **Transfer Characteristic & Bias Line** วาดเส้น Transfer ของอุปกรณ์จริง
  (JFET/d-MOSFET = Shockley, e-MOSFET = Square-law) และเส้น Bias Line ของวงจร
  บนแกน `VGS (V)`–`ID (mA)` แล้วทำเครื่องหมาย Q ด้วยพิกัด `(VGSQ, IDQ)` จากผล solver ตัวเดียวกับตาราง
- กราฟ **DC Drain Load Line** วาดเส้นโหลด `ID = (VDD − VDS)/(RD + RS)` บนแกน `VDS (V)`–`ID (mA)`
  และทำเครื่องหมาย Q ด้วยพิกัด `(VDSQ, IDQ)` จากผล solver ตัวเดียวกัน
  (ไม่นำ Shockley ไปวาดตัดกับ Drain Load Line บนแกนต่างกัน — ER-04)

ตรวจความสอดคล้องของพิกัด Q กับเส้นโหลดจริงจากข้อมูลที่รัน:

| Case | `(VDD − VDSQ)/(RD + RS)` จาก Observed (mA) | `IDQ` จาก Observed (mA) | ตรงกัน |
|---|---|---|---|
| EE01 | `(15 − 11.000)/(2 + 0) = 2.000` | 2.000 | ใช่ |
| EE02 | `(15 − 9.000)/(2 + 1) = 2.000` | 2.000 | ใช่ |
| EE03 | `(15 − 6.745967)/(1 + 1) = 4.127017` | 4.127017 | ใช่ |
| EE04 | `(15 − 8.750)/(0.5 + 0) = 12.500` | 12.500 | ใช่ |
| EE05 | `(15 − 9.000)/(2 + 1) = 2.000` | 2.000 | ใช่ |
| EE06 | `(15 − 7.113780)/(0.5 + 0.2) = 11.266028` | 11.266028 | ใช่ |
| EE07 | `(15 − 7.000)/(2 + 0) = 4.000` | 4.000 | ใช่ |
| EE08 | `(15 − 10.000)/(2 + 0.5) = 2.000` | 2.000 | ใช่ |
| EE09 | `(12 − 4.000)/(2 + 0) = 4.000` | 4.000 | ใช่ |

หลักฐานจากรันจริง:

- สคริปต์ตรวจพบว่าทั้ง 9 เคสมีข้อความ `Q (VGSQ = ..., IDQ = ...)` ใน SVG กราฟ Transfer
  และ `Q (VDSQ = ..., IDQ = ...)` ใน SVG กราฟ Load Line (`svg_transfer_has_Q = true`, `svg_load_has_Q = true`)
- เปิดเว็บจริงใน browser แล้ว submit EE02, EE03, EE09:
  - EE02 เห็น Q ที่ `VGSQ = −2.000 V, IDQ = 2.000 mA` บนกราฟ Transfer และ `VDSQ = 9.000 V, IDQ = 2.000 mA` บน Load Line
  - EE09 เห็น Q ที่ `VGSQ = 4.000 V, IDQ = 4.000 mA` บน Transfer (จุดตัดเส้น Square-law กับ Feedback Line) และ `VDSQ = 4.000 V, IDQ = 4.000 mA` บน Load Line
- กรณี `No physical root` ไม่มี marker Q บนกราฟทั้งสอง (ตรวจจากรันจริง: `svg_transfer_has_Q = false`, `svg_load_has_Q = false`)
  เพื่อไม่ให้ผู้ใช้เข้าใจผิดว่ามี Q-point ที่ใช้งานได้

---

## 4. Sensitivity — เปลี่ยนพารามิเตอร์แล้ว Q เปลี่ยนตามสมการ (ER-01)

| การเปลี่ยนแปลง | Expected (คำนวณมือ) | Observed (รันจริง) | คำอธิบายทางอิเล็กทรอนิกส์ |
|---|---|---|---|
| EE02: `RS` 1 → 2 kΩ | `ID = 1.219224 mA`, `VGS = −2.438447 V`, `VDS = 10.123106 V`, Saturation | IDQ = 1.219224 mA, VGSQ = −2.438447 V, VDSQ = 10.123106 V, overdrive = 1.561553 V, Saturation | `RS` เพิ่มขึ้นทำให้แรงดันตกคร่อม `RS` ต่อกระแสเดียวกันมากขึ้น → `VGS = −ID·RS` ติดลบมากขึ้น → กระแส `ID` ลดลง (negative feedback) และ `VDS = VDD − ID(RD+RS)` เพิ่มขึ้น |
| EE01: `VG` −2 → −3 V | `ID = 0.5 mA`, `VGS = −3 V`, `VDS = 14 V`, Saturation | IDQ = 0.500 mA, VGSQ = −3.000 V, VDSQ = 14.000 V, Saturation | Gate bias ติดลบมากขึ้นเข้าใกล้ pinch-off → `VGS` ลดลง → Shockley current ลดลงจาก 2 เป็น 0.5 mA → แรงดันตกคร่อม `RD` น้อยลง → `VD`/`VDS` สูงขึ้น |
| EE07: `VG` 4 → 5 V | `ID = 9 mA`, `VGS = 5 V`, `VD = VDS = −3 V` → อยู่นอกเงื่อนไข Saturation | IDQ = 9.000 mA, VGSQ = 5.000 V, VDSQ = −3.000 V, status `Model not applicable`, warning `UNRELIABLE` | `VG` สูงขึ้นทำให้ Square-law เรียกร้องกระแสสูงถึง 9 mA แต่ `RD = 2 kΩ` กับ `VDD = 15 V` ลด `VD` ได้ไม่พอ (ต้องการ 18 V drop) → `VDS` ติดลบและต่ำกว่า `VGS − VT = 3 V` แบบจำลอง Saturation จึงใช้ไม่ได้ ระบบต้องเตือนแทนการยืนยันผล |
| EE09: `VT` 2 → 3 V | `ID ≈ 3.557000 mA`, `VGS = VDS ≈ 4.886001 V`, Saturation | IDQ = 3.5569995 mA, VGSQ = VDSQ = 4.8860009 V, overdrive = 1.886001 V, Saturation | `VT` สูงขึ้นทำให้ overdrive `(VGS − VT)` ลดลงที่ `VGS` เดิม → กระแสลดลง → แรงดันตกคร่อม `RD` น้อยลง → จุด feedback `VG = VD` ขยับขึ้นมาที่ `VGS` สูงขึ้นแต่ยังคง `VDS ≥ VGS − VT` |
| EE04: `VG` 1 → 2 V (กรณีขอบเขต) | `VGS = 2 V`, `ID = 18 mA`, `VD = 15 − 18×0.5 = 6 V`, `VDS = 6 V`; overdrive `VGS − VP = 6 V` → `VDS = overdrive` | IDQ = 18.000 mA, VGSQ = 2.000 V, VDSQ = 6.000 V, overdrive = 6.000 V, Saturation | เป็นจุดขอบพอดีระหว่าง Saturation กับ Triode ที่กติกาโปรเจกต์กำหนดให้ `VDS = overdrive` นับเป็น Saturation (ถ้าเพิ่ม `VG` อีกจะตกลงเป็น Model not applicable) |

หลักฐาน ER-01 บนหน้าเว็บจริง: เปิด `/?case=EE02` แล้วแก้ช่อง `RS` จาก `1` เป็น `2` กด `คำนวณ Q-Point`
พบว่า IDQ เปลี่ยน `2.000 → 1.219 mA`, VGSQ เปลี่ยน `−2.000 → −2.438 V`, VDSQ เปลี่ยน `9.000 → 10.123 V`
และข้อความใน Schematic เปลี่ยนเป็น `RS = 2.000 kΩ` ตรงกับ input ปัจจุบัน (ไม่ใช่ค่าเดิมที่ค้างอยู่)

---

## 5. Model Limits — Cutoff / Operating Region ไม่ครอบคลุม / No physical root (ER-02)

| กรณีทดสอบ | Expected (คำนวณมือ) | Observed (รันจริง) | เหตุผลที่ต้องเตือน / ไม่ยืนยันผล |
|---|---|---|---|
| EE01 JFET fixed `VG = −5 V` | `VGS = −5 V < VP = −4 V` → `ID = 0 mA`, `VDS = VDD = 15 V`, `VG = −5 V`, `VS = 0`, `VD = 15 V`, Cutoff | IDQ = 0.000 mA, VGSQ = −5.000 V, VDSQ = 15.000 V, status `Cutoff`, warning `UNRELIABLE — อุปกรณ์อยู่ใน Cutoff: VGSQ = -5.000 V ≤ VP = -4.000 V, IDQ = 0.000 mA — ไม่ใช่ Q-point ที่ใช้งานได้ตามแบบจำลอง` | ช่องทาง JFET ถูก pinch-off ปิดสนิท กระแส drain เป็นศูนย์ อุปกรณ์ไม่ทำงานในโหมดขยายสัญญาณ จึงไม่ใช่ Q-point ที่แบบจำลอง Forward-Active/Saturation ใช้ยืนยันได้ |
| e-MOSFET divider `R1 = 450 kΩ, R2 = 50 kΩ` | `VG = 15×50/500 = 1.5 V ≤ VT = 2 V` → `ID = 0`, `VGS = 1.5 V`, `VDS = 15 V`, `VG = 1.5 V`, `VS = 0`, `VD = 15 V`, Cutoff | IDQ = 0.000 mA, VGSQ = 1.500 V, VDSQ = 15.000 V, VG = 1.500 V, VS = 0.000 V, VD = 15.000 V, status `Cutoff`, warning `UNRELIABLE — ... VGSQ = 1.500 V ≤ VT = 2.000 V ...` | `VGS` ต่ำกว่า threshold ทำให้ไม่มี inversion layer และไม่มี conducting channel → `ID = 0` ตาม Square-law; ต้องเตือนเพราะไม่มี Q-point ขยายสัญญาณ |
| EE02 Self-Bias `VDD = 6 V` (low VDD) | สมการ bias ยังให้ `ID = 2 mA`, `VGS = −2 V` แต่ `VDS = 6 − 2×(2+1) = 0 V`; overdrive `VGS − VP = 2 V` → `VDS < overdrive` → Model not applicable | IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 0.000 V, VG = 0.000 V, VS = 2.000 V, VD = 2.000 V, status `Model not applicable`, warning `UNRELIABLE — VDSQ = 0.000 V < VGSQ − VP = 2.000 V; แบบจำลองไม่ครอบคลุมกรณีนี้ (ไม่ใช่ Saturation)` | `VDS = 0 V` หมายความว่า drain-source ไม่มีแรงดันพอที่จะรักษา pinch-off ที่ drain อุปกรณ์เข้าสู่โหมด Triode/Ohmic ซึ่งสมการ Shockley แบบ Saturation ไม่ใช้ได้ จึงต้องติดป้าย `UNRELIABLE` และห้ามเรียกว่า Saturation |
| EE01 Fixed `VDD = 2 V, RD = 2 kΩ, VG = −2 V` (negative VDS) | `ID = 2 mA`, `VD = 2 − 2×2 = −2 V`, `VDS = −2 V`; overdrive `2 V` → `VDS < overdrive` (รวมค่าติดลบ) → Model not applicable | IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = −2.000 V, VD = −2.000 V, status `Model not applicable`, warning `UNRELIABLE — VDSQ = -2.000 V < VGSQ − VP = 2.000 V; ... (ไม่ใช่ Saturation)` | `VDS` ติดลบหมายถึง drain ต่ำกว่า source ซึ่งอยู่นอกขอบเขตของแบบจำลอง N-channel Saturation ทั้งสิ้น ระบบต้องไม่ใช้เงื่อนไข `VDS ≥ 0` กรองรากทิ้งแล้วรายงานว่าผ่าน — ต้องรายงานค่านี้พร้อมเตือนแบบ `UNRELIABLE` |
| JFET Divider `R1 = 100 kΩ, R2 = 400 kΩ, RS = 1 kΩ, RD = 1 kΩ, VDD = 15 V` | `VG = 15×400/500 = 12 V`; สมการ `VGS = 12 − ID` และ Shockley ให้ราก `VGS = 0.745 V > 0` (JFET ห้าม VGS บวก) และ `VGS = −10.745 V < VP = −4 V` (ไม่อยู่ใน conducting domain); เงื่อนไข Cutoff `VG ≤ VP` คือ `12 ≤ −4` ไม่จริง → ไม่มีรากทางกายภาพ | status `No physical root`; `IDQ = VGSQ = VDSQ = VG = VS = VD = None` (แสดงผลเป็น `—`), `equations = []`, warning `ไม่พบคำตอบทางกายภาพ: เส้น Bias Line ไม่ตัดกับกราฟ Transfer ในช่วงที่อุปกรณ์นำกระแส และเงื่อนไข Cutoff ก็ไม่สอดคล้องกับวงจร`; กราฟ 2 รูปยังแสดงแต่ไม่มี marker Q; schematic ยังแสดง | เส้น Bias Line อยู่สูงกว่าโดเมน conducting ของ JFET ทั้งช่วง (ตัดกับพาราโบลาที่ `VGS > 0` และ `VGS < VP`) วงจรนี้ไม่มีจุดทำงานที่สอดคล้องกับแบบจำลอง จึงต้องไม่รายงานตัวเลข Q หรือป้าย Saturation และไม่แสดงผลเก่าค้างจากโหมด/อินพุตก่อนหน้า |
| EE01 Fixed `VDD = 6 V, RD = 2 kΩ, VG = −2 V` (boundary) | `ID = 2 mA`, `VD = 6 − 4 = 2 V`, `VDS = 2 V`; overdrive `2 V` → `VDS = overdrive` | IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 2.000 V, status `Saturation`, warning = null | จุดขอบ `VDS = VGS − VP` ตามข้อกำหนดของโปรเจกต์ให้นับเป็น Saturation; เป็นการทดสอบว่าเงื่อนไขขอบไม่ทำให้เกิด warning ผิดพลาด |

หลักฐานฝั่งหน้าเว็บ/`UI`:

- `POST` ด้วย `VG = 1 V` กับ JFET Fixed → error ภาษาไทย `JFET N-channel รับ VGS บวกไม่ได้: VG ต้องไม่มากกว่า 0 V`
  ไม่มี `id="result"`, ไม่มี `<svg>`, ไม่มีคำว่า `Saturation`
- `POST` ด้วย `R1 = abc` → error ภาษาไทย `R1 [kΩ] ต้องเป็นตัวเลข (ไม่ใช่ข้อความหรือค่าว่าง)` และไม่มีผลลัพธ์/กราฟค้าง
- `POST` No physical root → หน้าเว็บแสดง `No physical root`, ช่องตัวเลขทุกช่องเป็น `—`, warning ภาษาไทย,
  ไม่มีคำว่า `Saturation`, ไม่มีข้อความ `Q-point` ในกราฟ, แต่ยังแสดง `<svg>` 3 ชิ้น (2 กราฟ + schematic)
- `POST` Cutoff → แสดง `Cutoff` + warning ที่มี `UNRELIABLE` และไม่มีคำว่า `Saturation`
- `POST` Model not applicable (low VDD / negative VDS) → แสดงตัวเลขพร้อม warning `UNRELIABLE` และข้อความ `(ไม่ใช่ Saturation)`

---

## 6. Browser / Flask Verification (รันจริง)

รัน Flask server จริงด้วยคำสั่งด้านบน แล้วทดสอบผ่าน browser tools (ไม่ใช่ Flask test client):

1. `GET /` → HTTP 200, หน้า `JFET · Self-Bias` แสดงเฉพาะช่อง `idss_ma`, `vp_v`, `vdd_v`, `rd_kohm`, `rs_kohm`
   ไม่มี `r1_kohm`, ไม่มี `<script>` และไม่มีผลลัพธ์ค้าง (`id="result"` ไม่มี)
2. `GET /?case=EE03` → prefill `IDSS=8, VP=-4, VDD=15, RD=1, RS=1, R1=400, R2=100`, heading `JFET · Voltage-Divider Bias`, ไม่มีผลลัพธ์
3. `GET /?case=EE09` → prefill `VT=2, K=1, VDD=12, RD=2`, heading `e-MOSFET · Drain-to-Gate Feedback`, ไม่มี `rs_kohm`/`r1_kohm`, ไม่มีผลลัพธ์
4. กด submit EE02 ผ่านปุ่มจริง → ผล `IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=9.000 V, VG=0.000 V, VS=2.000 V, VD=11.000 V`,
   สถานะ `Saturation`, `<svg>` 3 ชิ้น, สมการ 6 บรรทัด, console errors = `[]`
5. กด submit EE03 → `IDQ=4.127 mA, VGSQ=-1.127 V, VDSQ=6.746 V, VG=3.000 V, VS=4.127 V, VD=10.873 V`,
   สถานะ `Saturation`, `<svg>` 3 ชิ้น, สมการ 7 บรรทัด
6. กด submit EE09 → `IDQ=4.000 mA, VGSQ=4.000 V, VDSQ=4.000 V, VG=4.000 V, VS=0.000 V, VD=4.000 V`,
   สถานะ `Saturation`, `<svg>` 3 ชิ้น, console errors = `[]`
7. ทดสอบ ER-01 ใน browser: `/?case=EE02` แก้ `RS` เป็น `2` แล้ว submit → `IDQ=1.219 mA, VGSQ=-2.438 V, VDSQ=10.123 V`,
   schematic แสดง `RS = 2.000 kΩ` (input ปัจจุบัน)
8. ทดสอบ Error ใน browser: `EE01` แก้ `VG=1` → แสดง error ภาษาไทย, `id="result"` ไม่มี, `<svg>` = 0;
   `EE03` แก้ `R1=abc` → แสดง error ภาษาไทย, ไม่มีผลลัพธ์/กราฟค้าง
9. ทดสอบ Model Limits ใน browser: `EE01 VG=-5` → `Cutoff` + warning `UNRELIABLE`;
   `EE02 VDD=6` → `Model not applicable` + warning `VDSQ = 0.000 V < VGSQ − VP = 2.000 V ... (ไม่ใช่ Saturation)`;
   `EE03 R1=100, R2=400` → `No physical root`, ทุกช่อง `—`, warning, ไม่มี `Saturation`, `<svg>` 3 ชิ้น
10. ตรวจ console ระหว่างหน้าผลลัพธ์/กราฟ → ไม่มี error ใด ๆ

**สรุปหลักฐาน:** Coverage ครบ 9 เคส, Equation Consistency ครบ 3 ตระกูล, Graphical Q-point ตรงกับ
ตัวเลขบนกราฟทั้ง Transfer/Bias และ Drain Load Line, Sensitivity แสดงทิศทางตามสมการจริง,
Model Limits ครอบคลุม Cutoff / Model not applicable (รวม VDS ติดลบ) / No physical root
และ UI ผ่าน browser จริงโดยไม่ใช้ JavaScript

> หมายเหตุ: ข้อความ error บางรายการในหัวข้อ 6 เป็นข้อความจาก browser จริง ณ วันที่รัน
> ส่วนข้อความ validation มาตรฐานดูได้จาก `src/fet_validate.py` และ `tests/test_fet_validate.py`
