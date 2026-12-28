# Hợp đồng dữ liệu: Backend ↔ Frontend (Robot Tìm Kiếm Nạn Nhân)

> Các điểm đã chốt nằm ở mục 8. File này định nghĩa **hai bên nói chuyện với nhau bằng dữ liệu gì**, và **thuật toán ghi lại hành động của robot ra sao**. Mọi module khác (M1 → M6 trong `feat-overview.md`) đều dựa vào file này.

---

## 1. Ý tưởng cốt lõi

Giữ nguyên như đồ án Hút Bụi: Backend chạy thuật toán **một lần**, ghi lại mọi việc thành **danh sách bước (`steps`)**, trả toàn bộ cho frontend. Frontend chỉ **phát lại**.

Giống quay phim: backend là người quay, frontend là máy chiếu (tua nhanh, chậm, dừng, tới, lùi). Máy chiếu không cần biết cảnh quay thế nào.

Hệ quả:
- Pause / Next / Previous / đổi tốc độ **hoàn toàn nằm ở frontend**.
- Thuật toán không biết animation tồn tại, chỉ ghi lại hành động.

**Điểm khác so với bản Hút Bụi:** có **nhiều robot**, mỗi bước thuộc về 1 robot (`robot_id`), mỗi bước đi tới kèm **pin còn lại**, và có thêm vài loại bước cho sương mù và tác nhân hiểm họa.

---

## 2. Quy ước chung

| Quy ước | Giá trị |
|---|---|
| Ký hiệu ô | `"E"` (Empty), `"O"` (Obstacle), `"H"` (Hazard), `"V"` (Victim) |
| Tọa độ | `[row, col]`, gốc ở **góc trên trái**, row tăng xuống dưới, col tăng sang phải |
| Bản đồ | Mảng 2 chiều các ký hiệu ô, `grid[row][col]` |
| Định dạng | JSON, tên trường dùng `snake_case` |
| Hướng di chuyển | **4 hướng** (lên, xuống, trái, phải), không đi chéo |
| Robot id | Chuỗi `"R1"`, `"R2"`..., frontend gán theo thứ tự đặt |
| Chi phí ô | E = 1, H = 5 (hằng `HAZARD_COST`), do **backend** quyết định. Frontend không cần biết |

Robot **đứng trên** ô, nên `grid` không chứa robot. Robot và tác nhân hiểm họa được gửi riêng.

---

## 3. API

### 3.1. `GET /api/algorithms`: lấy danh sách thuật toán

Giữ nguyên bản Hút Bụi. Dữ liệu lấy từ `registry.py`, 6 nhóm. `id` của nhóm trùng tên thư mục nhóm: `uninformed`, `informed`, `local`, `complex_env`, `csp`, `adversarial`. Frontend dựa vào `adversarial` để biết khi nào cần tác nhân hiểm họa.

```json
{
  "groups": [
    {
      "id": "uninformed",
      "name": "Uninformed Search",
      "algorithms": [
        { "id": "bfs", "name": "Breadth-first search" }
      ]
    }
  ]
}
```

### 3.2. `POST /api/run`: chạy một thuật toán

**Request:**
```json
{
  "algorithm": "bfs",
  "grid": [
    ["E", "V", "O"],
    ["E", "H", "V"]
  ],
  "robots": [
    { "id": "R1", "start": [0, 0], "battery": 20, "can_enter_hazard": true },
    { "id": "R2", "start": [1, 0], "battery": 15, "can_enter_hazard": false }
  ],
  "hazard": null
}
```

| Trường | Ý nghĩa |
|---|---|
| `robots` | Danh sách robot theo thứ tự đặt. Các nhóm không phải CSP dùng **robot đầu tiên** (`robots[0]`) |
| `battery` | Pin ban đầu (số nguyên) |
| `can_enter_hazard` | Năng lực: có được vào ô H hay không |
| `hazard` | Vị trí xuất phát của tác nhân hiểm họa `[row, col]`, hoặc `null`. Chỉ nhóm Adversarial dùng; frontend chỉ gửi giá trị khác `null` khi thuật toán thuộc nhóm Adversarial |

**Response (có lời giải):**
```json
{
  "status": "solved",
  "message": "Đã cứu 2 nạn nhân",
  "fog": false,
  "steps": [
    { "type": "move",   "robot_id": "R1", "to": [0, 1], "battery": 19 },
    { "type": "rescue", "robot_id": "R1", "at": [0, 1] },
    { "type": "move",   "robot_id": "R1", "to": [1, 1], "battery": 14 },
    { "type": "move",   "robot_id": "R1", "to": [1, 2], "battery": 13 },
    { "type": "rescue", "robot_id": "R1", "at": [1, 2] }
  ]
}
```

(Ví dụ trên giả định đi vào ô H tốn 5 pin.)

**Response (không có lời giải)**, ví dụ nạn nhân bị vật cản bao kín hoặc robot hết pin:
```json
{
  "status": "no_solution",
  "message": "Không tìm được lời giải",
  "fog": false,
  "steps": []
}
```
`steps` có thể rỗng hoặc chứa những gì robot đã làm trước khi thuật toán dừng. Frontend phát lại bình thường rồi hiển thị `message`.

**Response (lỗi)**, ví dụ `algorithm` không tồn tại: HTTP `404`, body `{ "error": "..." }`. Không validate gì thêm.

**Trường `output` (tùy chọn)**: văn bản nhiều dòng để hiện ở bảng "Chi tiết thực thi" (ví dụ kế hoạch có điều kiện của AND-OR, bảng phân công của CSP). Có `output` thì frontend hiện **nguyên văn**; không có (backend không trả trường này) thì frontend **tự sinh** văn bản từ `steps` (xem `ui-overview.md`, mục 4.1). Ví dụ:
```json
{
  "status": "solved",
  "message": "Đã cứu 2 nạn nhân",
  "fog": false,
  "output": "R1: cứu nạn nhân (0, 1)\nR2: cứu nạn nhân (3, 2)",
  "steps": [ ... ]
}
```

---

## 4. Các loại bước (`steps`)

Mỗi bước là một object có trường `type`. **Chạy tuần tự, mỗi bước thuộc đúng 1 robot** (hoặc tác nhân hiểm họa).

### 4.1. Hai loại bước cơ bản (mọi nhóm)

| `type` | Trường | Ý nghĩa |
|---|---|---|
| `move` | `robot_id`, `to: [row, col]`, `battery` | Robot đi sang **1 ô kề** (4 hướng). `battery` là **pin còn lại sau bước này** |
| `rescue` | `robot_id`, `at: [row, col]` | Robot cứu nạn nhân ở ô đang đứng: ô `V` → đã cứu. **Không tốn pin** |

### 4.2. Loại bước mở rộng *(chi tiết chốt khi viết đặc tả từng nhóm)*

| `type` | Trường | Dùng cho | Ý nghĩa |
|---|---|---|---|
| `reveal` | `robot_id`, `cells: [[row, col], ...]` | Complex Environment | Robot nhìn thấy các ô này, gỡ sương mù |
| `hazard_move` | `to: [row, col]` | Adversarial | Tác nhân hiểm họa đi sang 1 ô kề |

Cờ **`fog`** ở cấp response: `true` thì ở `index = 0` **mọi ô bị phủ sương mù**, và các bước `reveal` (do thuật toán ghi, kể cả vùng nhìn thấy ngay từ ô xuất phát) gỡ dần. `false` thì không có sương mù. Thuật toán nhóm Complex Environment gọi `recorder.set_fog()` một lần ở đầu để bật cờ này.
Riêng **No Observation**: robot không nhìn thấy gì nên không có bước `reveal`, bản đồ giữ nguyên sương mù suốt quá trình.

### 4.3. Nguyên tắc mở rộng

Khi một nhóm thuật toán cần thể hiện thứ khác (ví dụ tô sáng cặp robot-nạn nhân đã được CSP gán), ta **thêm loại bước mới**. Frontend **bỏ qua loại bước nó chưa biết**, nên thuật toán cũ và giao diện cũ không bị ảnh hưởng. Đúng nguyên tắc "thêm, không sửa cái cũ".

---

## 5. Frontend phát lại thế nào (Next / Previous)

Frontend giữ một con trỏ `index` chạy từ `0` đến `steps.length`:

- `index = 0`: **trạng thái ban đầu** (bản đồ gốc, robot ở `start`, pin ban đầu, hiểm họa ở `hazard`).
- `index = i`: trạng thái **sau khi áp dụng `steps[0]` … `steps[i-1]`**.

**Next** = `index + 1`. **Previous** = `index - 1`: **lùi đúng 1 bước**.

| Bước vừa chạy | Bấm Previous thì |
|---|---|
| `move` | Robot đó đi lại về ô cũ, **pin trở về giá trị trước bước** |
| `rescue` ô `[r, c]` | Ô `[r, c]` trở lại thành `V` chưa cứu |
| `reveal` | Các ô vừa lộ phủ sương mù lại (trừ ô còn được `reveal` trước đó nhìn thấy) |
| `hazard_move` | Tác nhân hiểm họa đi về ô cũ |

Bước không cần chứa thông tin "hoàn tác". Khi cần biết trạng thái ở một `index`, frontend tính bằng cách áp dụng các bước từ đầu đến đó **ở bên trong** (bản đồ nhỏ nên tức thì). Người dùng luôn thấy **lùi từng bước một**, không bao giờ nhảy về trạng thái đầu.

Pin hiển thị ở hàng mỗi robot trong menu (`US4.7`): lấy từ trường `battery` của bước `move` gần nhất của robot đó, hoặc pin ban đầu nếu robot chưa đi bước nào.

---

## 6. Phía Python: thuật toán ghi bước ra sao

Thuật toán không tự tạo JSON. Nó chỉ gọi `recorder`, recorder lo đóng gói.

**Recorder** (`core/recorder.py`) cung cấp:

| Lệnh | Ghi ra bước |
|---|---|
| `recorder.move(robot_id, (row, col), battery)` | `{ "type": "move", "robot_id": ..., "to": [row, col], "battery": ... }` |
| `recorder.rescue(robot_id, (row, col))` | `{ "type": "rescue", "robot_id": ..., "at": [row, col] }` |
| `recorder.reveal(robot_id, cells)` | `{ "type": "reveal", "robot_id": ..., "cells": [...] }` |
| `recorder.hazard_move((row, col))` | `{ "type": "hazard_move", "to": [row, col] }` |
| `recorder.set_fog()` | Không ghi bước. Đặt cờ `fog: true` của response |
| `recorder.set_output(text)` | Không ghi bước. Gắn chuỗi nhiều dòng làm trường `output` của response. Không gọi thì response không có trường `output` |

**Robot** (`core/robot.py`, file mới): lớp nhỏ giữ `id`, `start`, `battery`, `can_enter_hazard`. `routes.py` dựng danh sách `Robot` từ request rồi đưa cho thuật toán.

**Khuôn thuật toán** (`algorithms/base.py`):

```python
class Algorithm:
    id = ""  # "bfs"
    name = ""  # "Breadth-first search"
    group = ""  # "uninformed"

    def run(self, grid, robots, hazard, recorder) -> bool:
        """Trả True nếu cứu được hết nạn nhân, False nếu không."""
        raise NotImplementedError
```

**Ví dụ thuật toán viết ra sẽ trông như vậy** (minh họa, không phải code cuối):

```python
class BFS(Algorithm):
    id = "bfs"
    name = "Breadth-first search"
    group = "uninformed"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]  # nhóm không phải CSP dùng robot đầu tiên
        battery = robot.battery
        # ... logic BFS tìm đường đến nạn nhân gần nhất ...
        for pos in path:
            battery -= grid.cost(pos)
            recorder.move(robot.id, pos, battery)
            if grid.is_victim(pos):
                recorder.rescue(robot.id, pos)
        return True
```

Người viết thuật toán chỉ nghĩ về logic và gọi `recorder` đúng chỗ. Không có dòng nào liên quan animation.

**Việc phải sửa/thêm ở `core/`** (so với bản Hút Bụi): `grid.py` (hằng số E/O/H/V, `cost(pos)`, kiểm tra robot có vào được ô H không, `neighbors` theo năng lực robot), `recorder.py` (thêm `robot_id`, `battery`, `rescue`, `set_fog`), thêm `robot.py`. Theo nguyên tắc cũ, các khái niệm riêng của từng nhóm (belief state, trạng thái CSP...) thêm bằng **file mới**, không nhồi vào `grid.py`.

**Việc của `routes.py`:** nhận request → dựng `Grid` và danh sách `Robot` → tạo `recorder` → gọi `algorithm.run(...)` → đóng gói `status` / `message` / `fog` / `output` / `steps` thành response (`fog` và `output` lấy từ `recorder`, `output` chỉ có khi thuật toán gắn).

---

## 7. Hợp đồng về pin

- Mỗi bước `move` trừ pin bằng chi phí của **ô đích** (E = 1, H cao hơn).
- Thuật toán **tự đảm bảo** không ghi bước `move` khi pin không đủ; recorder không kiểm tra.
- Robot không có `can_enter_hazard` thì thuật toán không được đưa robot vào ô H.
- Robot hết pin giữa chừng, không cứu hết được nạn nhân thì `status = "no_solution"`.

---

## 8. Các điểm đã chốt

1. **Robot đi 4 hướng**, không đi chéo.
2. **Cứu là bước `rescue` riêng**, không tự động khi robot bước vào ô V.
3. **Previous lùi đúng 1 bước**, không về trạng thái đầu.
4. **`message` chỉ có 2 câu cố định** ("Đã cứu N nạn nhân" / "Không tìm được lời giải"). Lý do chi tiết khi vô nghiệm để mở rộng sau.
5. **Các bước chạy tuần tự**, mỗi bước thuộc đúng 1 robot (`robot_id`).
6. **Mỗi bước `move` có `battery`** (pin còn lại sau bước) để giao diện hiển thị pin khi phát lại.
7. **Nhóm không phải CSP dùng `robots[0]`**; chỉ CSP và Adversarial dùng nhiều robot.
8. **Chi phí ô do backend quyết định**, frontend không biết.
9. **Cứu nạn nhân không tốn pin**, chỉ bước `move` tốn pin.
10. **Cờ `fog`, bước `reveal` và `hazard_move`** đã nằm trong hợp đồng. Bán kính nhìn và cách tác nhân hiểm họa cản robot chốt ở đặc tả nhóm Complex Environment và Adversarial.
11. **`id` robot là chuỗi `"R1"`, `"R2"`...**, frontend gán theo thứ tự đặt và **đánh lại liên tục khi xóa robot** (xóa R2 thì R3 thành R2), nên `robots[0]` luôn là R1.
12. **Trường `output` tùy chọn** cho bảng "Chi tiết thực thi": thuật toán gắn bằng `recorder.set_output(text)`; không có thì frontend tự sinh từ `steps`.
13. **`HAZARD_COST = 5`** (chi phí đi vào ô H), nằm ở backend.