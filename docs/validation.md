# validation.md — jfet-analyzer (B6806514)

## วิธีตรวจ

- **Expected** = คำนวณด้วยมือจากสมการ โดยแทนค่าลงสมการให้เห็นขั้นตอน
  (ไม่นำค่าจากโปรแกรมมาเป็นคำตอบอ้างอิง ตามที่ใบงานห้ามไว้)
- **Observed** = ผลที่ได้จากการรันโปรแกรมจริง ด้วยคำสั่งที่ระบุไว้ทุกกรณี
- ชื่อเคส **J1–J6 ตรงตามตาราง Step 7 ของใบงาน Lab 05**
- หน่วยที่ใช้ตลอด: `mA / kΩ / V` → `mA × kΩ = V` (ไม่แปลงหน่วย)
- สมการที่ใช้: `ID = IDSS(1 − VGS/VP)²`, `VGS = −ID·RS`,
  `VDS = VDD − ID(RD + RS)`, เงื่อนไข Saturation `VDS ≥ VGS − VP`

---

## J1 — Transfer ที่ VGS = 0

**Input**
```
python -m src.cli --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --vgs 0
```

**Expected (คำนวณมือ)**
```
ID = IDSS(1 − VGS/VP)²
   = 8(1 − 0/(−4))²
   = 8(1 − 0)²
   = 8(1)²
   = 8.000 mA                      (ต้องเท่ากับ IDSS)
```

**Observed**
```
ID @ VGS = 0.000 V = 8.000 mA
```

**PASS** ✅ — ID เท่ากับ IDSS ตามสมการ Shockley ที่ VGS = 0

---

## J2 — Transfer ที่ VGS = VP (ขอบ Cutoff)

**Input**
```
python -m src.cli --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --vgs -4
```

**Expected (คำนวณมือ)**
```
ID = 8(1 − (−4)/(−4))²
   = 8(1 − 1)²
   = 8(0)²
   = 0.000 mA                      (ที่ Pinch-off กระแสเข้าใกล้ศูนย์)
```

**Observed**
```
ID @ VGS = -4.000 V = 0.000 mA
```

**PASS** ✅ — ที่ VGS = VP กระแสเป็นศูนย์ ยังอยู่ในช่วงที่ Shockley ใช้ได้ (ไม่ error)

---

## J3 — Transfer ที่ VGS = −2 V (VP/2)

**Input**
```
python -m src.cli --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --vgs -2
```

**Expected (คำนวณมือ)**
```
ID = 8(1 − (−2)/(−4))²
   = 8(1 − 0.5)²
   = 8(0.5)²
   = 8(0.25)
   = 2.000 mA                      (หนึ่งในสี่ของ IDSS)
```

**Observed**
```
ID @ VGS = -2.000 V = 2.000 mA
```

**PASS** ✅ — แทนค่าด้วย Shockley แล้วตรงกับ ¼·IDSS

---

## J4 — Self-bias Q-point ปกติ (VDD = 15 V)

**Input**
```
python -m src.cli --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --vgs -2
```

**Expected (คำนวณมือ)**

หา ID จากเงื่อนไข self-bias ร่วมกับ Shockley:

```
VGS = −ID·RS = −ID·1 = −ID
ID  = 8(1 + VGS/4)²                 (เพราะ VP = −4)

แทน VGS = −ID:
ID = 8(1 − ID/4)²
ID = 8(1 − ID/2 + ID²/16)
ID = 8 − 4ID + ID²/2
0  = ID² − 10ID + 16
   = (ID − 2)(ID − 8)

รากที่ได้: ID = 2 mA และ ID = 8 mA
คัดราก:  ID = 8 → VGS = −8 V < VP = −4 V  → นอกช่วง Shockley → ปฏิเสธ
         ID = 2 → VGS = −2 V ∈ [−4, 0]    → รากทางฟิสิกส์ → ยอมรับ

VGSQ = −ID·RS = −2 × 1 = −2.000 V
IDQ  = 2.000 mA
VDSQ = VDD − ID(RD+RS) = 15 − 2(2+1) = 15 − 6 = 9.000 V

ตรวจ region: VGSQ − VP = −2 − (−4) = 2 V
             VDSQ = 9 V ≥ 2 V  → Saturation
```

**Observed**
```
VGSQ = -2.000 V
IDQ  = 2.000 mA
VDSQ = 9.000 V
Status: Saturation
```

**PASS** ✅ — Q-point ตรงกับรากทางฟิสิกส์ และอยู่ใน Saturation
(การเลือกใช้ bisection บนช่วง [VP, 0] ทำให้ไม่มีโอกาสได้รากผิด ID = 8 mA)

---

## J5 — แบบจำลองใช้ไม่ได้ (VDD = 6 V)

**Input**
```
python -m src.cli --idss 8 --vp -4 --vdd 6 --rd 2 --rs 1 --vgs -2
```

**Expected (คำนวณมือ)**
```
กระแส Q-point ไม่ขึ้นกับ VDD (สมการ solve ใช้แค่ IDSS, VP, RS)
IDQ  = 2.000 mA
VGSQ = −2.000 V

VDSQ = VDD − ID(RD+RS) = 6 − 2(3) = 6 − 6 = 0.000 V

ตรวจ region: VGSQ − VP = 2 V
             VDSQ = 0 V < 2 V  → ไม่ผ่าน
ต้องขึ้น Warning / Model not applicable
และต้องไม่รายงานว่าเป็น Q-point ที่เชื่อถือได้
```

**Observed**
```
VGSQ = -2.000 V
IDQ  = 2.000 mA
VDSQ = 0.000 V
Status: Model not applicable
WARNING: UNRELIABLE — VDSQ = 0.000 V < VGSQ - VP = 2.000 V; แบบจำลอง Shockley ไม่ครอบคลุมกรณีนี้
```

**PASS** ✅ — โปรแกรมแสดงตัวเลขแต่ติดป้าย `UNRELIABLE` และ Status ไม่ใช่ Saturation
(ไม่โชว์ `-0.000` — ปัญหา negative zero ที่พบตอนรันจริงถูกแก้แล้ว)

---

## J6 — Input Validation / Model Limit (VP ≥ 0 หรือ VGS > 0)

### J6a — VP เป็นบวก

**Input**
```
python -m src.cli --idss 8 --vp 4 --vdd 15 --rd 2 --rs 1 --vgs -2
```

**Expected (ตาม Contract)**
```
VP = VGS(off) ต้องติดลบเสมอสำหรับ N-channel
VP = +4 → ปฏิเสธทันที ไม่คำนวณ ไม่มีผลลัพธ์
```

**Observed**
```
ERROR: VP ต้องติดลบ (N-channel) และต้องไม่เป็นศูนย์ [V]
```
exit code = 2, ไม่มีบรรทัด `IDQ` ปรากฏ

**PASS** ✅ — error ภาษาไทย และไม่มีผลลัพธ์ค้าง (Error ≠ result)

### J6b — VGS เป็นบวก

**Input**
```
python -m src.cli --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --vgs 1
```

**Expected (ตาม Contract)**
```
VGS > 0 อยู่นอกขอบเขต Lab 5 (สมการ Shockley ใช้ได้เฉพาะ VP ≤ VGS ≤ 0)
VGS = +1 → ปฏิเสธทันที ไม่คำนวณ ไม่มีผลลัพธ์
```

**Observed**
```
ERROR: VGS ต้องไม่มากกว่า 0 V (นอกขอบเขตของ Lab 5)
```
exit code = 2, ไม่มีบรรทัด `IDQ` ปรากฏ

**PASS** ✅ — ปฏิเสธ input นอกขอบเขตด้วย error ภาษาไทย และไม่มีผลลัพธ์ค้าง

---

## สรุปผล

| Case | สิ่งที่ตรวจ | ผล |
|---|---|---|
| J1 | ID ที่ VGS = 0 เท่ากับ IDSS | PASS |
| J2 | ID ที่ VGS = VP เข้าใกล้ 0 (Cutoff) | PASS |
| J3 | ID ที่ VGS = VP/2 เท่ากับ ¼ IDSS | PASS |
| J4 | Self-bias Q-point + เลือกรากทางฟิสิกส์ + Saturation | PASS |
| J5 | ตรวจ region เมื่อ VDD ต่ำ → Warning / UNRELIABLE | PASS |
| J6 | ปฏิเสธ input ผิด (VP ≥ 0 หรือ VGS > 0) ไม่มีผลลัพธ์ | PASS |

**จำนวนกรณี:** 6 (มากกว่าขั้นต่ำ 4 ตามที่ใบงานกำหนด)
**Unit test:** `python -m unittest discover -s tests -v` → 24 tests OK
**กราฟ:** `outputs/transfer_curve.png` — แกน `VGS (V)` / `ID (mA)` มีหน่วยครบ 81 จุด และทำเครื่องหมายจุด Q `(VGSQ, IDQ)` บนกราฟ (สีแดงเมื่อ Saturation, สีส้มพร้อมข้อความ `Model not applicable` เมื่อแบบจำลองใช้ไม่ได้)
