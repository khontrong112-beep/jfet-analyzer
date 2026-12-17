# design.md — jfet-analyzer (B6806514)

> **สถานะเอกสาร:** ร่างโดยนักศึกษา + ข้อเสนอของ AI ที่ยังรอการอนุมัติ
> ส่วนที่ทำเครื่องหมาย `[AI PROPOSAL]` ยังไม่ถือว่าอนุมัติ — นักศึกษาต้องอ่านแล้วเคาะหรือแก้เอง

---

## 1. Problem Statement

นักศึกษาที่เรียน Engineering Electronics ต้องไบอัส N-channel JFET ด้วยวงจร self-bias
แต่ค่า IDSS และ VP จาก datasheet ให้มาเป็นช่วง ไม่ใช่ค่าเดียว จึงต้องเดาค่าแล้วคำนวณ
Q-point ซ้ำด้วยมือทุกครั้ง ทำให้เสี่ยงเลือกค่าที่ไม่ตรงกับอุปกรณ์จริงและตรวจสอบพลาดได้ยาก

โปรแกรม `jfet-analyzer` รับพารามิเตอร์อุปกรณ์และวงจร แล้วคำนวณจุดทำงานพร้อมแจ้งว่า
แบบจำลอง Shockley ยังใช้ได้กับค่านั้นหรือไม่

**ข้อควรระวังหลักของโปรเจกต์นี้:** หน่วย mA/kΩ vs A/Ω — ถ้าเอา mA ไปคูณกับ Ω ตรง ๆ
จะผิด 1000 เท่า ต้องใช้หน่วยให้เป็นระบบเดียวกันก่อนคูณทุกครั้ง

---

## 2. Functional Requirements

| ID | ข้อกำหนด | Input | Output |
|---|---|---|---|
| FR-01 | คำนวณกระแส ID ที่ VGS ค่าเดียวด้วยสมการ Shockley ในช่วง VP ≤ VGS ≤ 0 | `IDSS`, `VP`, `VGS` | `ID [mA]` + สถานะของจุดนั้น (Conducting / Cutoff) |
| FR-02 | สร้างชุดข้อมูล VGS จาก VP ถึง 0 แล้ววาด Transfer Curve | `IDSS`, `VP` | กราฟ `ID [mA]` vs `VGS [V]` พร้อมแกนมีหน่วย + ไฟล์ `outputs/transfer_curve.png` |
| FR-03 | แก้สมการ self-bias (`VGS = −ID·RS`) หา Q-point ที่สอดคล้องทั้งสองสมการ | `VDD`, `RD`, `RS`, `IDSS`, `VP` | `IDQ [mA]`, `VGSQ [V]`, `VDSQ [V]` |
| FR-04 | ตรวจ operating region และออก Status | ผลจาก FR-03 | `Status` = `Saturation` / `Model not applicable` |
| FR-05 | ตรวจสอบ input และปฏิเสธค่าที่ผิดก่อนคำนวณ | input ทั้งหมด | ข้อความ error ภาษาไทย และ **ไม่มีผลลัพธ์ใด ๆ ออกมา** |

`[AI PROPOSAL]` หมายเหตุ FR-01: ข้อนี้คือช่อง `VGS` ที่เพิ่มเข้ามาใน AI Review
เพื่อให้ตรวจ Transfer Model เป็นตัวเลขได้ ไม่ต้องอ่านจากกราฟ

---

## 3. Non-functional Requirements

| ID | ข้อกำหนด |
|---|---|
| NFR-01 | ทุกค่าที่แสดงต้องมีหน่วยกำกับ และปัดเศษด้วยจำนวนตำแหน่งเดียวกันทุกครั้ง |
| NFR-02 | input ผิดต้องไม่ทำให้โปรแกรมล้ม และต้องไม่มีผลลัพธ์ค้างอยู่ |
| NFR-03 | รันซ้ำได้ด้วยคำสั่งเดียวโดยไม่ต้องแก้โค้ด |
| NFR-04 | `[AI PROPOSAL]` จำนวนจุดกราฟคงที่ 81 จุด เพื่อให้ผลเทียบกันได้ทุกครั้ง |

---

## 4. Acceptance Criteria

| ID | กรณี | Input | Expected Behavior |
|---|---|---|---|
| AC-01 | VGS = 0 | `VGS = 0`, IDSS = 8, VP = −4 | `ID = IDSS` (8 mA) |
| AC-02 | VGS = VP | `VGS = VP`, IDSS = 8, VP = −4 | `ID ≈ 0` (Cutoff) |
| AC-03 | Q-point ปกติ | VDD = 15, RD = 2, RS = 1, IDSS = 8, VP = −4 | ได้ `IDQ`, `VGSQ`, `VDSQ` และ `Status = Saturation` |
| AC-04 | `[AI PROPOSAL]` แบบจำลองใช้ไม่ได้ | VDD = 6, RD = 2, RS = 1 | ขึ้น Warning / `Model not applicable` **และไม่รายงานว่าเป็น Q-point ที่เชื่อถือได้** |
| AC-05 | `[AI PROPOSAL]` input ผิดทางฟิสิกส์ | `VP ≥ 0` (หรือ `VGS > 0`) | error ภาษาไทย ไม่มีผลลัพธ์ |
| AC-06 | `[AI PROPOSAL]` input ผิดทางรูปแบบ | ใส่ตัวอักษรแทนตัวเลข หรือ `R ≤ 0` | error ภาษาไทย ไม่มีผลลัพธ์ |

> ตัวเลขคำตอบจริงไปอยู่ใน `docs/validation.md` ที่คำนวณด้วยมือ — ไม่ใส่ใน design

---

## 5. Input / Output Contract

**หน่วยหลักของระบบ: `mA / kΩ / V`** — ไม่แปลงหน่วยที่ใดในโปรแกรม เพราะ `mA × kΩ = V` ตรงตัว

| ชื่อ | หน่วย | ขอบเขต | เงื่อนไข error | หมายเหตุ |
|---|---|---|---|---|
| `IDSS` | mA | `> 0` | `≤ 0` → error | กระแสที่ VGS = 0 |
| `VP` | V | `< 0` | `≥ 0` → error | N-channel เท่านั้น |
| `VDD` | V | `> 0` | `≤ 0` → error | |
| `RD` | kΩ | `> 0` | `≤ 0` → error | |
| `RS` | kΩ | `> 0` | `≤ 0` → error | |
| `VGS` | V | `VP ≤ VGS ≤ 0` | `> 0` → error | `VGS < VP` **ไม่ใช่ error** แต่เป็น Cutoff (`ID = 0`) |

Output: `ID [mA]`, `IDQ [mA]`, `VGSQ [V]`, `VDSQ [V]`, `Status` (ข้อความ),
`outputs/transfer_curve.png`, exit code (`0` = สำเร็จ, `2` = input ผิด)

---

## 6. Out-of-Scope

- AC analysis / Bode / Transient
- MOSFET และ P-channel JFET
- ผลของอุณหภูมิและ parameter sweep (future work — ทำไม่ทันในคาบ)
- การ fit ค่าจาก datasheet ช่วงกว้าง
- Web UI และ SPICE/ngspice

---

## 7. Architecture — Data Flow

```mermaid
flowchart TD
    A["CLI input<br/>IDSS [mA] · VP [V] · VDD [V]<br/>RD [kΩ] · RS [kΩ] · VGS [V]"] --> V{"validate.py<br/>ตรวจหน่วยและช่วงค่า"}

    V -- "ผิด" --> E["ข้อความ error ภาษาไทย<br/>( ไม่มีผลลัพธ์ใด ๆ)"]

    V -- "ผ่าน" --> T1["jfet_model.id_at_vgs()<br/>Shockley: VP ≤ VGS ≤ 0"]
    V -- "ผ่าน" --> T2["jfet_model.curve_points()<br/>81 จุด จาก VP ถึง 0"]
    V -- "ผ่าน" --> S1["self_bias.solve_q_point()<br/>bisection: f(VGS)=0"]

    T1 --> OUT1["ID [mA] ที่ VGS ที่กรอก"]
    T2 --> PLOT["plot.save_transfer_curve()<br/>outputs/transfer_curve.png"]
    S1 --> REG{"self_bias.check_region()<br/>VDS ≥ VGS − VP ?"}

    REG -- "ผ่าน" --> OK["IDQ · VGSQ · VDSQ<br/>Status = Saturation"]
    REG -- "ไม่ผ่าน" --> WARN["IDQ · VGSQ · VDSQ<br/>Status = Model not applicable<br/>UNRELIABLE"]

    OUT1 --> PRINT["พิมพ์ผลทางจอ"]
    OK --> PRINT
    WARN --> PRINT
    PLOT --> PRINT
```

### หน้าที่ของแต่ละโมดูล

| โมดูล | รับอะไร | คืนอะไร | ห้ามทำ |
|---|---|---|---|
| `src/validate.py` | ค่าดิบจาก CLI | ค่าที่ผ่านการตรวจ หรือ `ValidationError` | คำนวณฟิสิกส์ |
| `src/jfet_model.py` | `IDSS`, `VP`, `VGS` | `ID [mA]` หรือรายการจุด `(VGS, ID)` | อ่าน/เขียนไฟล์, พิมพ์ผล |
| `src/self_bias.py` | `VDD`, `RD`, `RS`, `IDSS`, `VP` | dict: `IDQ`, `VGSQ`, `VDSQ`, `status` | วาดกราฟ |
| `src/plot.py` | รายการจุด `(VGS, ID)` | ไฟล์ PNG | คำนวณสมการ |
| `src/cli.py` | `sys.argv` | ข้อความบนจอ + exit code | มีสมการอยู่ในไฟล์นี้ |

### เส้นทางข้อมูลที่ต้องตรวจ

`Input → Validate → (Transfer | Self-Bias) → Result + Plot` — ถ้า Validate ไม่ผ่าน
เส้นทางจะจบที่ error ทันที ไม่มีเส้นทางอ้อมไปยัง Transfer หรือ Self-Bias

---

## 8. การอนุมัติแบบ

- [x] `Design reviewed and approved by me` — 15 ธ.ค. 2569
- เหตุผลที่เลือกโครงสร้างนี้: *(เติมเอง 1 ประโยค ด้วยคำของคุณ)*
