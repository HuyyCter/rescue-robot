# Mô hình bài toán tìm đường cứu nạn nhân (dùng chung Uninformed + Informed)

> Áp dụng cho **6 thuật toán** của 2 nhóm Uninformed (BFS, UCS, IDS) và Informed (Greedy, A*, RBFS). Các nhóm khác (Local, CSP, Complex Environment, Adversarial) tự mô hình hóa riêng, theo nguyên tắc số 6 trong `project-structure.md`.
> Mã giả gốc của các thuật toán nằm trong `pseudo-code.md`; hai file `algo-uninformed.md` và `algo-informed.md` ánh xạ từng mã giả vào mô hình này.

---

## 1. Bài toán

- Dùng **1 robot** (`robots[0]`, đã chốt ở `feat-overview.md`), bản đồ **đã biết đầy đủ**.
- Tìm chuỗi hành động (đi, cứu) để **cứu hết nạn nhân** mà **không hết pin**.
- Thuật toán tự quyết thứ tự cứu các nạn nhân (không phân công trước).

---

## 2. Định nghĩa bài toán (`problem.py`)

| Thành phần | Định nghĩa |
|---|---|
| **State** | `(pos, victims, battery)`: vị trí robot `(row, col)`, tập **nạn nhân còn lại** (`frozenset` các vị trí), pin còn lại (số nguyên) |
| **Initial state** | `(robot.start, frozenset(mọi ô V), robot.battery)` |
| **Actions(state)** | Theo thứ tự cố định: (1) `("rescue", pos)` nếu `pos` thuộc `victims`; (2) `("move", ô_kề)` lần lượt **lên, xuống, phải, trái**, chỉ lấy ô kề mà robot đi được (không phải O; không phải H nếu robot không có năng lực) **và** `cost(ô_kề) <= battery` |
| **Result(state, action)** | `rescue`: bỏ `pos` khỏi `victims`. `move`: đổi `pos`, `battery -= cost(ô_đích)` |
| **Step cost** | `move`: `grid.cost(ô_đích)` (E = 1, H = `HAZARD_COST` = 5). `rescue`: **0** |
| **Goal test** | `victims` rỗng |
| **Heuristic** | Chỉ nhóm Informed dùng, xem `algo-informed.md` |

`problem.py` viết thành **lớp `Problem(grid, robot)`** với các phương thức `initial_state`, `is_goal`, `actions`, `result`, `step_cost`, `heuristic`, để mã thuật toán đọc giống mã giả (`problem.actions(node.state)`...).

### Vì sao pin nằm trong state

1. **Mọi thuật toán đều tôn trọng pin**: `actions` đã loại bước đi không đủ pin, nên không thuật toán nào cần tự kiểm tra.
2. **IDS và RBFS luôn dừng.** Cả hai không có tập `explored`; nếu state không có pin thì cây tìm kiếm vô hạn (robot đi vòng mãi), gặp bản đồ vô nghiệm sẽ chạy không bao giờ dừng. Có pin trong state, mỗi `move` tốn ít nhất 1 pin nên độ sâu tối đa là `pin ban đầu + số nạn nhân`.
3. **Ghi bước dễ**: pin sau mỗi bước nằm sẵn trong state của node, `record_path` đọc ra ghi vào `recorder.move(..., battery)`.

Hệ quả cần nhớ: `path_cost` của một node luôn bằng `pin ban đầu − pin còn lại`, nên **mỗi state chỉ có đúng một `path_cost`**. Các nhánh "thay node cũ trong frontier bằng node tốt hơn" trong mã giả UCS / Greedy / A* vẫn được viết đúng mã giả, nhưng với bài toán này **không bao giờ chạy tới**.

---

## 3. Node và các hàm hỗ trợ (`node.py`)

| Thành phần | Thay đổi | Vai trò |
|---|---|---|
| `Node(state, parent, action, step_cost)` | Giữ nguyên | `state`, `parent`, `action`, `depth`, `path_cost` |
| `child_node(problem, node, action)` | **Mới** | Dựng node con: `state = problem.result(...)`, `step_cost = problem.step_cost(...)`. Là hàm `child_node` trong mã giả |
| `record_path(goal_node, robot_id, recorder)` | **Sửa** | Lần ngược `parent` về gốc, rồi ghi theo thứ tự xuôi: `("move", t)` → `recorder.move(robot_id, t, node.state[2])`; `("rescue", p)` → `recorder.rescue(robot_id, p)` |
| `PriorityFrontier` | **Mới** | Hàng đợi ưu tiên cho UCS, Greedy, A* (xem dưới) |

### `PriorityFrontier`

Hàng đợi ưu tiên **có tra cứu theo state và thay thế node**, vì mã giả cần "child có trong frontier không" và "thay node cũ bằng node mới".

| Phương thức | Ý nghĩa |
|---|---|
| `add(node, priority)` | Thêm node; nếu state đã có thì **thay** node cũ |
| `pop()` | Lấy node có `priority` nhỏ nhất; hai node bằng nhau thì lấy node **vào trước** |
| `__contains__(state)` | State có trong frontier không |
| `priority_of(state)` | Độ ưu tiên hiện tại của state trong frontier |
| `__len__()` | Số node trong frontier (để kiểm tra "frontier is not empty") |

Cài đặt gợi ý: `heapq` kèm bộ đếm để phá hòa, và xóa lười (node bị thay đánh dấu cũ, `pop()` bỏ qua). Nằm chung trong `node.py` để 3 thuật toán không phải tự viết lại.

---

## 4. Khung `run()` của mỗi thuật toán

Hàm tìm kiếm viết **đúng như mã giả**, trả về **node đích** (hoặc `None` nếu failure). `run()` chỉ bọc bên ngoài:

```python
class BreadthFirstSearch(Algorithm):
    id = "bfs"
    name = "Breadth-first search"
    group = "uninformed"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = Problem(grid, robot)
        goal = breadth_first_search(problem)  # đúng mã giả
        if goal is None:
            return False  # failure: steps rỗng
        record_path(goal, robot.id, recorder)
        return True
```

Tách như vậy để mã giả đọc độc lập với phần ghi bước, nên giảng viên đối chiếu dễ.

---

## 5. Trường hợp biên

| Tình huống | Kết quả |
|---|---|
| Không có nạn nhân nào | Initial state đã là goal, trả `True`, `steps` rỗng, message "Đã cứu 0 nạn nhân" |
| Robot xuất phát trên ô V | `rescue` là action đầu tiên có thể chọn |
| Nạn nhân bị O bao kín, hoặc vào ô H mà robot không có năng lực | Không có đường, failure, `steps` rỗng, `status = "no_solution"` |
| Pin không đủ để cứu hết | `actions` không sinh bước đi vượt pin, failure, `steps` rỗng |

Khi failure, các thuật toán trong 2 nhóm này **không ghi bước nào** (không có "đi dở rồi dừng").

---

## 6. Giới hạn

- Chỉ **đường đi cuối cùng** được ghi thành `steps`. Quá trình duyệt (frontier, explored) không hiển thị lên giao diện.
- Số state tối đa khoảng `số ô × 2^(số nạn nhân) × (pin + 1)`. Giới hạn đã chốt: bản đồ tối đa 10×10, tối đa 5 nạn nhân, pin tối đa 99. IDS và RBFS nhạy nhất, có thể chạy rất lâu khi bản đồ lớn, pin lớn hoặc vô nghiệm: **lưu ý khi trình bày** (xem 2 file nhóm).

---

## 7. Các điểm đã chốt

1. **Pin nằm trong state** `(pos, victims, battery)`.
2. **`problem.py` là lớp `Problem(grid, robot)`**; **`node.py` thêm `child_node` và `PriorityFrontier`**, sửa `record_path`.
3. Cứu nạn nhân tốn 0 pin; thứ tự `actions`: `rescue` trước, rồi lên, xuống, phải, trái.
4. Failure thì không ghi bước nào.