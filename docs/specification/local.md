# Đặc tả nhóm Local Search: Hill-climbing, Local Beam Search, Simulated Annealing

> Nhóm này **không dùng** `Problem` / `node.py` của Uninformed + Informed. State ở đây là **thứ tự ghé các nạn nhân**, nên có mô hình riêng trong file phụ `local/tour.py`.
> Mã giả gốc là mã giả Local Search của cô (đã gửi), được chép lại ở từng mục bên dưới. Thư mục: `backend/algorithms/local/`.
> Dùng **1 robot** (`robots[0]`), bản đồ đã biết đầy đủ, giống nhóm trước.

---

## 1. Mô hình bài toán (`local/tour.py`)

Bài toán: cho robot xuất phát ở `start` và `n` nạn nhân, tìm **thứ tự cứu** sao cho tổng pin tiêu hao nhỏ nhất (đi một chiều, không quay về).

| Thành phần | Định nghĩa |
|---|---|
| **State** | Một hoán vị thứ tự cứu: `tuple` các vị trí nạn nhân, ví dụ `((0,1), (3,2), (2,0))` |
| **Initial state** (Hill-climbing, SA) | Nạn nhân quét theo hàng từ trên xuống, trái sang phải (cố định) |
| **Initial states** (Beam) | `k` hoán vị ngẫu nhiên, khác nhau từng đôi (`k = min(k, n!)`) |
| **Successors(state)** | Mọi hoán vị có được bằng cách **hoán đổi chỗ 2 nạn nhân** trong thứ tự, duyệt cặp `(i, j)` với `i < j` theo thứ tự tăng dần (`n(n−1)/2` successor) |
| **Chi phí 1 đoạn** `leg(a, b)` | Pin tiêu hao của **đường rẻ nhất** từ `a` đến `b` (tính chi phí ô đích: E = 1, H = `HAZARD_COST`; chỉ vào ô H nếu robot có năng lực). Không có đường thì `∞` |
| **Tổng chi phí** `total(state)` | `leg(start, v1) + leg(v1, v2) + … + leg(v(n−1), vn)` |
| **VALUE(state)** | `−total(state)`, trong đó đoạn `∞` được tính bằng hằng `UNREACHABLE = 10**6` để so sánh được (tránh `∞ − ∞`) |
| **Goal** (chỉ Local Beam dùng) | `total(state) <= robot.battery` (thứ tự đủ pin để cứu hết) |

Chi phí các đoạn tính **một lần** khi dựng mô hình: chạy Dijkstra (viết tay bằng `heapq`, khoảng 15 dòng, **không phải thuật toán hiển thị trên giao diện**) từ `start` và từ từng nạn nhân, lưu luôn đường đi để ghi bước ở mục 6.

### `TourProblem(grid, robot)`: các phương thức

| Phương thức | Vai trò |
|---|---|
| `initial_state()` | Thứ tự quét hàng (cho Hill-climbing, SA) |
| `random_state(rng)` | Một hoán vị ngẫu nhiên (cho SA không cần, cho Beam) |
| `successors(state)` | Danh sách successor theo thứ tự cặp `(i, j)` |
| `random_successor(state, rng)` | Một successor chọn ngẫu nhiên (cho SA) |
| `value(state)` | VALUE như bảng trên |
| `is_goal(state)` | Goal của Local Beam |
| `record(state, robot_id, recorder)` | Ghi bước theo thứ tự (mục 6), trả `True` nếu cứu hết |

Hằng số dùng chung: `SEED = 42` (xem mục 7), `UNREACHABLE = 10**6`.

---

## 2. Hill-climbing (`hill_climbing.py`)

**Mã giả của cô:**
```
function HILL-CLIMBING(problem):
    current = problem.initial_state
    loop:
        neighbor = a highest-valued successor of current
        if VALUE(neighbor) <= VALUE(current): return current
        current = neighbor
```

| Mã giả | Code |
|---|---|
| `problem.initial_state` | `tour.initial_state()` |
| `a highest-valued successor` | Duyệt `tour.successors(current)`, lấy `VALUE` lớn nhất; **hòa thì lấy cái đứng trước** (cặp `(i, j)` nhỏ hơn) |
| `VALUE(...)` | `tour.value(...)` |
| Kết quả | Trả về state (thứ tự), **luôn trả về một thứ tự** (không có failure) |

**Đặc điểm khi chạy:**
- Hoàn toàn xác định (không ngẫu nhiên): cùng bản đồ luôn ra cùng kết quả.
- Có thể dừng ở **tối ưu cục bộ** (thứ tự chưa tốt nhất nhưng không hoán đổi cặp nào cải thiện được). Với 2 đến 3 nạn nhân thường vẫn ra tối ưu; từ khoảng 4 đến 5 nạn nhân trở lên mới dễ thấy hiện tượng này khi demo.
- Luôn dừng: mỗi bước `VALUE` tăng chặt, số hoán vị hữu hạn.

---

## 3. Simulated Annealing (`simulated_annealing.py`)

**Mã giả của cô:**
```
function SIMULATED-ANNEALING(problem, schedule):
    current = problem.initial_state
    for t = 1 to infinity:
        T = schedule(t)
        if T == 0:
            return current
        next = a randomly selected successor of current
        delta = VALUE(next) - VALUE(current)
        if delta > 0:
            current = next
        else:
            current = next with probability exp(delta / T)
```

| Mã giả | Code |
|---|---|
| `schedule(t)` | `max(0, T0 * (1 - t / STEPS))` với `T0 = 20`, `STEPS = 200`: giảm tuyến tính, **bằng đúng 0 tại `t = 200`** nên điều kiện `T == 0` chắc chắn xảy ra |
| `for t = 1 to infinity` | `for t in itertools.count(1):` |
| `a randomly selected successor` | `tour.random_successor(current, rng)` |
| `with probability exp(delta / T)` | `if rng.random() < math.exp(delta / T): current = next` (`delta <= 0` nên `exp` không tràn số; `delta = 0` thì xác suất là 1) |
| Kết quả | Trả về `current` **tại thời điểm `T = 0`** (đúng mã giả, không phải trạng thái tốt nhất từng gặp), luôn là một thứ tự |

**Đặc điểm khi chạy:**
- Đầu quá trình `T` lớn nên chấp nhận cả thứ tự tệ hơn (thoát tối ưu cục bộ); cuối quá trình `T` nhỏ dần nên gần như chỉ nhận thứ tự tốt hơn.
- Có ngẫu nhiên nhưng dùng `rng = random.Random(SEED)` nên **cùng bản đồ luôn ra cùng kết quả**.
- Luôn dừng sau đúng 200 vòng.

---

## 4. Local Beam Search (`local_beam.py`)

**Mã giả của cô:**
```
function LOCAL-BEAM-SEARCH(problem, k):
    states = k randomly generated states
    loop:
        if any state is a goal:
            return that state
        successors = all successors of all states
        if successors is empty:
            return failure
        states = the k best states from successors
```

| Mã giả | Code |
|---|---|
| `k` | Hằng `K = 3` đầu file |
| `k randomly generated states` | `k` lần `tour.random_state(rng)`, bỏ trùng cho đến đủ `k` (`k = min(K, n!)`) |
| `any state is a goal` | `tour.is_goal(state)`; nhiều state cùng là goal thì lấy cái **đứng trước** trong `states` |
| `all successors of all states` | Gộp `tour.successors(s)` của mọi `s` trong `states` |
| `successors is empty` | Chỉ xảy ra khi `n < 2` (không có cặp để hoán đổi) |
| `k best states` | Sắp theo `VALUE` giảm dần (hòa thì giữ thứ tự sinh ra), lấy `k` đầu |
| Kết quả | Trả về state là goal, hoặc `None` (failure) |

### Bổ sung ngoài mã giả (ghi rõ trong code là "ngoài mã giả")

1. **Dừng khi không cải thiện** *(đã chốt)*: sau khi chọn `k` state mới, nếu `VALUE` tốt nhất của chúng **không lớn hơn** `VALUE` tốt nhất của vòng trước thì trả `failure`. Lý do: với `n >= 2` thì `successors` không bao giờ rỗng, nên nếu không tồn tại thứ tự nào đủ pin thì `loop` chạy mãi. Bổ sung này không làm mất goal: vòng trước chưa có goal nên `VALUE` tốt nhất `< −pin`, `VALUE` không cải thiện thì vòng mới cũng không thể có goal.
2. **`successors` gom thành tập, bỏ trùng**: hai state khác nhau có thể sinh cùng một successor, không bỏ trùng thì `k` state chọn ra có thể là `k` bản sao của cùng một thứ tự, làm "chùm" mất ý nghĩa.

**Đặc điểm khi chạy:**
- Có ngẫu nhiên ở bước khởi tạo (`rng = random.Random(SEED)`), nên cùng bản đồ luôn ra cùng kết quả.
- Là thuật toán **duy nhất trong nhóm có khái niệm goal**: tìm thứ tự **đủ pin**, không nhất thiết tối ưu.
- Luôn dừng: `VALUE` tốt nhất tăng chặt qua các vòng (hữu hạn hoán vị).

---

## 5. Cách 3 thuật toán khác nhau khi pin không đủ

| Thuật toán | Kết quả | `steps` | `status` |
|---|---|---|---|
| **Hill-climbing, SA** | Luôn trả một thứ tự tối ưu cục bộ. Robot đi theo thứ tự đó cho đến khi bước kế tiếp không đủ pin thì dừng | Giữ phần đã đi | `no_solution` nếu chưa cứu hết, `solved` nếu cứu hết |
| **Local Beam** | Không có thứ tự đủ pin thì `failure` | **Rỗng** | `no_solution` |

Lý do khác nhóm Uninformed/Informed: ở nhóm Local, pin **không nằm trong state**, chỉ ảnh hưởng khi thực thi lộ trình. Cách này cho thấy rõ "tối ưu cục bộ nhưng vẫn không đủ pin".

---

## 6. Khung `run()` và ghi bước

```python
class HillClimbing(Algorithm):
    id = "hill_climbing"
    name = "Hill-climbing search"
    group = "local"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        tour = TourProblem(grid, robot)
        if len(tour.victims) == 0:
            return True  # không có nạn nhân: steps rỗng
        state = hill_climbing(tour)  # đúng mã giả
        return tour.record(state, robot.id, recorder)
```

`local_beam.py` khác một dòng: nếu hàm Beam trả `None` thì `return False` (không ghi bước), còn lại gọi `tour.record(...)`.

**`tour.record(state, robot_id, recorder)`:**
```
pos ← robot.start;  battery ← robot.battery
for each victim in state (theo thứ tự):
    path ← đường rẻ nhất từ pos đến victim (đã lưu từ Dijkstra), không gồm pos
    if không có đường: return False
    for each cell in path:
        if grid.cost(cell) > battery: return False      // hết pin, dừng tại chỗ
        battery ← battery − grid.cost(cell)
        recorder.move(robot_id, cell, battery)
    recorder.rescue(robot_id, victim)                    // không tốn pin
    pos ← victim
return True
```

- Robot xuất phát trên ô nạn nhân thì `path` rỗng, `rescue` ngay.
- Trả `False` khi dừng giữa chừng: `steps` giữ phần đã ghi, `status = "no_solution"` (đúng hợp đồng ở `data-contract.md`).

---

## 7. Tính ngẫu nhiên và tham số

- `SEED = 42` cố định (hằng trong `tour.py`); mỗi lần chạy tạo `rng = random.Random(SEED)` mới, nên **cùng bản đồ, cùng cấu hình luôn ra cùng kết quả** để giảng viên chạy lại được.
- Tham số đặt hằng ở đầu file, chỉnh lại khi demo: `K = 3` (Beam); `T0 = 20`, `STEPS = 200` (SA).

---

## 8. Trường hợp biên

| Tình huống | Xử lý |
|---|---|
| 0 nạn nhân | `run()` trả `True`, `steps` rỗng (message "Đã cứu 0 nạn nhân") |
| 1 nạn nhân | Hill-climbing, SA trả luôn state ban đầu (không có successor); Beam kiểm tra goal, không đủ pin thì `failure`. Sau đó `record` như bình thường |
| Nạn nhân không có đường tới (bị O bao kín, hoặc ô H mà robot không có năng lực) | `leg = ∞`, VALUE dùng `UNREACHABLE` nên các thứ tự được so sánh được và nạn nhân đó bị đẩy về **cuối** thứ tự. Robot cứu hết các nạn nhân đến được rồi dừng trước đoạn không có đường: `steps` giữ phần đã làm, `status = "no_solution"`. Local Beam thì `failure` vì thứ tự nào cũng không đủ pin |
| `k` lớn hơn số hoán vị `n!` | Dùng `k = min(K, n!)` |

---

## 9. Các điểm đã chốt

1. **Mô hình**: state là thứ tự ghé nạn nhân, successor là hoán đổi 2 nạn nhân, VALUE là `−tổng pin tiêu hao`.
2. **Local Beam**: goal là thứ tự đủ pin; **thêm dừng khi không cải thiện** (ngoài mã giả).
3. **Hill-climbing và SA** luôn trả thứ tự, robot đi tới khi hết pin; **Local Beam** failure thì `steps` rỗng.
4. **Seed cố định** (42), kết quả lặp lại được.
5. Initial state quét hàng cho Hill-climbing và SA; Beam dùng `k = 3` hoán vị ngẫu nhiên; SA `T = 20 × (1 − t/200)`.
6. **Bổ sung nhỏ mình tự thêm ở Beam:** `successors` bỏ trùng (mục 4). Nếu bạn muốn đúng từng chữ mã giả thì báo để bỏ.