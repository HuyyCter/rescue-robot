# Đặc tả nhóm Complex Environment: AND-OR, No Observation, Partially Observable

> Nhóm này **không dùng** `Problem` thường của Uninformed + Informed cho 2 thuật toán belief, nhưng **AND-OR tái dùng `Problem`** (thêm hàm `results`). Mã giả AND-OR của cô và các bước Partially Observable / No Observation (do giảng viên trình bày, không có mã giả) nằm trong `complex_env.md` cô đưa; file này chỉ nói **áp vào project thế nào**.
> Thư mục: `backend/algorithms/complex_env/`. Dùng **1 robot** (`robots[0]`), tham số `hazard` không dùng.
> Các điểm "mô hình hóa" (không có trong mã giả / các bước của cô) được đánh dấu **[mô hình]**; phần thuật toán giữ đúng mã giả và các bước.

---

## 1. Tổng quan hai nhánh

| | AND-OR | Partially Observable, No Observation |
|---|---|---|
| Cái robot không chắc | **Kết quả** của một hành động (trượt hay không) | **Mình đang đứng ở đâu** (mất định vị) |
| Cái robot biết | Bản đồ, và quan sát được state sau mỗi hành động | Bản đồ, vị trí nạn nhân; **không quan sát gì thêm** sau khi bắt đầu |
| Lời giải | **Kế hoạch có điều kiện** (cây, rẽ nhánh theo kết quả) | **Chuỗi hành động cố định**, đúng với mọi vị trí xuất phát có thể |
| Thuật toán | AND-OR-SEARCH (đúng mã giả) | **BFS y như cũ**, node là một **tập** state (belief state) |
| Sương mù (`fog`) | Không | Có |

Hai thuật toán belief chỉ khác nhau ở **Initial Belief State (IBS)**, phần còn lại giống hệt nhau (đúng như file của cô).

---

## 2. AND-OR Search (`and_or.py`)

### 2.1. Mô hình [mô hình]

AND-OR cần môi trường mà một hành động có thể cho **nhiều kết quả**. Project chưa có sẵn nguồn này nên thêm một nguồn, đã chốt: **ô H bị trượt**.

Dùng lại `Problem(grid, robot)` (state `(pos, victims, battery)`, `actions`, `is_goal`...), thêm lớp con `SlipProblem` chỉ có thêm hàm `results(state, action)` (đúng tên `RESULTS` trong mã giả, trả về **danh sách state**):

| Hành động | `results(state, action)` |
|---|---|
| `("rescue", pos)` | 1 kết quả: `Problem.result(...)` như cũ |
| `("move", t)` với `t` **không** phải ô H | 1 kết quả: `Problem.result(...)` như cũ |
| `("move", t)` với `t` là ô **H** | **Kết quả 1 (dừng):** robot dừng ở `t`, pin `−cost(t)`. **Kết quả 2 (trượt):** robot trượt thêm 1 ô theo cùng hướng sang `b = t + hướng`, pin `−cost(t) − cost(b)` |

Kết quả 2 **chỉ có** khi: `b` trong bản đồ, robot đi vào được `b` (không phải O; không phải H nếu thiếu năng lực), và pin đủ cho cả hai ô (`cost(t) + cost(b) <= pin`). Không đủ điều kiện thì ô H chỉ có kết quả 1. Trượt **không trượt tiếp** (nếu `b` cũng là ô H thì robot dừng ở `b`).

Thứ tự kết quả luôn là **[dừng, trượt]**. `actions(state)` giữ nguyên của `Problem` (cứu trước, rồi lên, xuống, phải, trái; bước đi chỉ lấy nếu `cost(ô đích) <= pin`).

Hệ quả: robot **không có năng lực vào H** thì không bao giờ gặp trượt, AND-OR chạy như tìm kế hoạch bình thường (mọi `results` chỉ có 1 phần tử). Muốn thấy rẽ nhánh thì dùng robot có năng lực và bản đồ có ô H.

### 2.2. Mã giả của cô → code

```
function AND-OR-SEARCH(problem):
    return OR-SEARCH(problem.initial_state, problem, [])

function OR-SEARCH(state, problem, path):
    if GOAL-TEST(state): return empty_plan
    if state in path: return failure
    for each action in ACTIONS(state):
        plan = AND-SEARCH(RESULTS(state, action), problem, path + [state])
        if plan != failure: return [action, plan]
    return failure

function AND-SEARCH(states, problem, path):
    conditional_plan = {}
    for each state in states:
        plan = OR-SEARCH(state, problem, path)
        if plan == failure: return failure
        conditional_plan[state] = plan
    return conditional_plan
```

| Mã giả | Code |
|---|---|
| `GOAL-TEST(state)` | `problem.is_goal(state)` (không còn nạn nhân) |
| `ACTIONS(state)` | `problem.actions(state)` |
| `RESULTS(state, action)` | `problem.results(state, action)` (mục 2.1) |
| `path` | `list`; `path + [state]`; `state in path` |
| `empty_plan` | `[]` |
| `failure` | `None` (so sánh bằng `is None`, **không** dùng `if not plan` vì `[]` là kế hoạch hợp lệ) |
| `[action, plan]` | `[action, and_plan]`: list 2 phần tử |
| `conditional_plan` | `dict` `{state: or_plan}` |

Ba hàm `and_or_search`, `or_search`, `and_search` viết **đúng thứ tự và nhánh của mã giả**, không thêm bớt (không `explored`, không ghi nhớ). Điều kiện dừng vòng lặp là `state in path`; trong bài này pin giảm sau mỗi bước đi nên state không lặp lại.

Hàm tìm kiếm trả về **kế hoạch** hoặc `None`; `run()` bọc bên ngoài (mục 2.4).

### 2.3. Đặc điểm khi chạy

- Duyệt kiểu **tìm sâu** theo thứ tự `actions`, lấy **kế hoạch đầu tiên tìm được**, nên kế hoạch có thể **đi vòng, không ngắn nhất**.
- Kế hoạch **đúng với mọi kết quả** của mọi ô H trên đường đi, kể cả pin (state có pin).
- Khi một hành động có nhiều kết quả mà **một kết quả không có kế hoạch** thì cả hành động đó bị loại (`AND-SEARCH` trả failure), robot chọn hành động khác. Vì vậy kế hoạch có thể tránh ô H nếu đi qua ô H không an toàn về pin.
- Không có `explored` nên **chậm hoặc treo** khi bản đồ lớn, pin lớn (99), hoặc vô nghiệm (xem mục 5).

### 2.4. Khung `run()` và ghi bước

```python
class AndOrSearch(Algorithm):
    id = "and_or"
    name = "AND-OR search"
    group = "complex_env"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = SlipProblem(grid, robot)
        plan = and_or_search(problem)  # đúng mã giả
        if plan is None:
            return False  # failure: steps rỗng, không có output
        recorder.set_output(format_plan(plan))  # kế hoạch đầy đủ
        record_scenario(problem, plan, robot.id, recorder)  # 1 kịch bản để phát
        return True
```

**Kịch bản phát lại (đã chốt: luôn trượt khi có thể):** frontend chỉ phát được một chuỗi bước, nên `record_scenario` đi theo kế hoạch từ state đầu, mỗi lần `results` có 2 kết quả thì **chọn kết quả cuối (trượt)**, có 1 thì lấy kết quả đó:

```
state ← initial_state; plan ← kế hoạch
while plan ≠ []:
    [action, and_plan] ← plan
    new_state ← results(state, action)[-1]
    ghi bước (xem dưới)
    plan ← and_plan[new_state]
    state ← new_state
```

Ghi bước cho một hành động:
- `("rescue", p)`: `recorder.rescue(robot_id, p)`.
- `("move", t)`, kết quả dừng: `recorder.move(robot_id, t, pin_mới)`.
- `("move", t)`, kết quả trượt sang `b`: **hai** bước `move`: `move(robot_id, t, pin_sau_khi_vào_t)` rồi `move(robot_id, b, pin_mới)`, vì mỗi bước `move` chỉ sang 1 ô kề (hợp đồng dữ liệu).

**`output` ("Chi tiết thực thi"):** văn bản kế hoạch có điều kiện, `format_plan(plan)`:
- Mỗi hành động một dòng: `R1: đi tới (r, c)` hoặc `R1: cứu nạn nhân tại (r, c)`.
- Hành động chỉ có **1** kết quả: các dòng tiếp theo nối ngay bên dưới, không thêm dòng điều kiện.
- Hành động có **nhiều** kết quả: mỗi nhánh có một dòng `nếu robot ở (r, c), pin P:` rồi kế hoạch con **thụt vào 2 dấu cách**.
- Kế hoạch rỗng (0 nạn nhân): `Không có nạn nhân nào, không cần hành động.`

Ví dụ (minh họa) bản đồ 1 hàng `E H E V`, robot ở ô trái cùng, pin 30:

```
R1: đi tới (0, 1)
nếu robot ở (0, 1), pin 25:
  R1: đi tới (0, 2)
  R1: đi tới (0, 3)
  R1: cứu nạn nhân tại (0, 3)
nếu robot ở (0, 2), pin 24:
  R1: đi tới (0, 3)
  R1: cứu nạn nhân tại (0, 3)
```

Phát lại (luôn trượt): robot đi `(0,1)` rồi `(0,2)` (hai bước `move`), `(0,3)`, cứu.

### 2.5. Trường hợp biên

| Tình huống | Kết quả |
|---|---|
| 0 nạn nhân | `plan = []`, `solved`, `steps` rỗng, `output` = "Không có nạn nhân nào..." |
| Không có kế hoạch (nạn nhân bị bao kín, pin không đủ, ô H không an toàn mà là đường duy nhất) | Failure: `no_solution`, `steps` rỗng |
| Robot xuất phát trên ô V | `rescue` là hành động đầu tiên có thể chọn |
| Robot không có năng lực H | Không có trượt, kế hoạch là chuỗi hành động thẳng |

---

## 3. Partially Observable và No Observation: belief state

Đây là **BFS bình thường**, node là một **belief state** (tập state vật lý), đúng file của cô.

### 3.1. Mô hình bài toán [mô hình]

Chuyển 4 thứ ở mục 7 của file cô vào project (bản đồ và vị trí nạn nhân **đã biết**, robot **mất định vị**: không biết mình đang ở ô nào):

| Thành phần | Định nghĩa |
|---|---|
| **State vật lý** | `(pos, victims)`: vị trí robot, `frozenset` các nạn nhân còn lại. **Không có pin** (pin tính lúc ghi bước, mục 3.5) |
| **Hành động** (mọi belief đều thử cả 5, theo thứ tự) | `rescue`, `up`, `down`, `right`, `left` |
| **Áp 1 hành động lên 1 state** | `rescue`: nếu `pos` thuộc `victims` thì bỏ `pos` khỏi `victims`, ngược lại **giữ nguyên**. Hướng đi: nếu ô đích đi vào được (trong bản đồ, không phải O, không phải H nếu thiếu năng lực) thì đổi `pos`, ngược lại **đứng yên** (đụng tường, như `Left` khi đã ở A trong file của cô) |
| **Đích** | Belief state mà **mọi** state trong tập đều có `victims` rỗng |
| **Belief state** | `frozenset` các state vật lý (hashable, so sánh được bằng `==`) |

**Initial Belief State:**

| Thuật toán | IBS |
|---|---|
| **Partially Observable** | Robot **biết loại ô mình đang đứng** (E, H hoặc V). IBS = `{(ô, mọi nạn nhân)}` với **mọi ô cùng loại** với ô xuất phát. Giống "biết phòng mình đang đứng là dơ" trong file của cô |
| **No Observation** | Robot không biết gì. IBS = `{(ô, mọi nạn nhân)}` với **mọi ô robot đi vào được**, cộng thêm ô xuất phát (để IBS luôn chứa trạng thái thật, kể cả khi robot không có năng lực mà được đặt trên ô H) |

"Mọi nạn nhân" là toàn bộ ô V của bản đồ (robot chưa cứu ai).

### 3.2. Các bước của cô → code

| Bước (mục 3.2 của file cô) | Code |
|---|---|
| 1. Khởi tạo node là IBS, đặt vào frontier | Node đầu `Node(IBS)` |
| 2. Dùng BFS, lấy node đầu frontier | **Dùng lại nguyên hàm `breadth_first_search` của `uninformed/bfs.py`** (không viết lại, không sửa) |
| 3. Áp từng action cho cả tập | `result(belief, action) = frozenset(áp action lên từng state trong belief)` |
| 4. Loại trùng | `frozenset` tự loại trùng, tập thường nhỏ dần |
| 5. Node trùng (đã trong explored hoặc frontier) thì bỏ qua | Phần `explored` / `frontier_states` có sẵn trong `breadth_first_search`, so sánh nguyên cả tập |
| 6. Dừng khi mọi state trong tập là đích | `is_goal(belief) = all(len(victims) == 0 ...)`, kiểm tra **lúc sinh node con** (đúng `bfs`, và đúng "Lưu ý khi cài đặt" của cô) |
| 7. Lời giải là chuỗi action | Lần ngược `parent` từ node đích, lấy `action` |

Để dùng lại được `breadth_first_search`, lớp `BeliefProblem(grid, robot, ibs)` (trong `belief.py`) có cùng giao diện với `Problem`: `initial_state` (= IBS), `is_goal`, `actions`, `result`, `step_cost` (không dùng, trả 1). Đúng ý "bfs không cần sửa" trong file của cô.

Kết quả của BFS là **chuỗi action cố định**, đường đi **ít bước nhất** (không tính chi phí), đúng với mọi vị trí xuất phát trong IBS. Vì `rescue` và đụng tường không đổi state thì các bước đó bị loại ở bước 5 (node trùng).

### 3.3. Khung `run()`

`partially_observable.py` và `no_observation.py` là hai file mỏng, chỉ khác cách dựng IBS; phần chung nằm trong `belief.py`.

```python
class PartiallyObservable(Algorithm):
    id = "partially_observable"
    name = "Partially observable (belief state)"
    group = "complex_env"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        recorder.set_fog()
        problem = BeliefProblem(grid, robot, ibs_partially_observable(grid, robot))
        goal = breadth_first_search(problem)  # BFS y như cũ
        if goal is None:
            return False
        recorder.reveal(
            robot.id, [robot.start]
        )  # quan sát ban đầu (chỉ Partially Observable)
        return execute(grid, robot, plan_of(goal), recorder)
```

`NoObservation` giống hệt, chỉ khác dùng `ibs_no_observation` và **không có dòng `reveal`**.

### 3.4. Sương mù [mô hình, đã chốt]

- Cả hai gọi `recorder.set_fog()` ngay đầu `run()`: bản đồ phủ sương mù từ `index = 0`.
- **Partially Observable:** đúng 1 bước `reveal` ở **đầu** chuỗi bước, gỡ sương mù ô xuất phát (bán kính nhìn = 0, đúng quan sát "biết loại ô mình đứng" đã dùng để dựng IBS). Không có `reveal` nào khác. Failure thì không ghi bước nào, kể cả `reveal`.
- **No Observation:** không có `reveal`, bản đồ giữ sương mù suốt quá trình (đúng `data-contract.md`).
- Vì ô còn sương mù hiện `?`, robot cứu xong **không thấy dấu ✓ trên bản đồ**; việc cứu xem ở bảng "Chi tiết thực thi" và bộ đếm bước. (Đã chốt; không sửa frontend.)

### 3.5. Ghi bước: `execute(grid, robot, plan, recorder)`

Robot đi theo chuỗi action ở **vị trí xuất phát thật** `robot.start`, với pin `robot.battery` và tập nạn nhân thật. Với mỗi action trong chuỗi, áp **đúng luật chuyển trạng thái ở mục 3.1** lên state thật, nhưng chỉ ghi bước khi có thay đổi:

```
pos ← robot.start;  battery ← robot.battery;  victims ← mọi ô V
for each action in plan:
    if action = rescue:
        if pos in victims: victims ← victims − {pos};  recorder.rescue(robot_id, pos)
        // không thì không làm gì, không ghi bước
    else:
        target ← pos + hướng
        if không đi vào được target: continue            // đụng tường, đứng yên, không ghi bước
        if cost(target) > battery: return False           // hết pin, dừng tại chỗ
        battery ← battery − cost(target);  pos ← target
        recorder.move(robot_id, pos, battery)
return len(victims) == 0
```

- Chuỗi tìm được đúng với mọi vị trí xuất phát trong IBS nên về lý thuyết cứu hết mọi nạn nhân; kết quả `False` chỉ xảy ra khi **hết pin giữa chừng** (pin không nằm trong state). Khi đó `steps` giữ phần đã làm, `status = "no_solution"` (cùng quy ước với nhóm Local).
- Bước đụng tường và `rescue` vô ích **không ghi** thành bước, nên số bước phát lại có thể ít hơn độ dài chuỗi action.

### 3.6. `output` ("Chi tiết thực thi")

Một văn bản ngắn, **không liệt kê từng state** (belief có thể tới hàng trăm state):

```
Belief ban đầu: 12 trạng thái
Kế hoạch (đúng với mọi vị trí xuất phát có thể): Lên, Lên, Phải, Cứu
1. Lên → belief còn 8 trạng thái
2. Lên → belief còn 4 trạng thái
3. Phải → belief còn 4 trạng thái
4. Cứu → belief còn 1 trạng thái
```

Tên hành động: `rescue` = Cứu, `up` = Lên, `down` = Xuống, `right` = Phải, `left` = Trái. Số trạng thái là kích thước belief sau khi áp từng action trong chuỗi (tính lại từ IBS bằng `result`). Chuỗi rỗng (0 nạn nhân): `Belief ban đầu: N trạng thái` và dòng `Không cần hành động nào.`

### 3.7. Trường hợp biên

| Tình huống | Kết quả |
|---|---|
| 0 nạn nhân | IBS đã là đích: chuỗi rỗng, `solved`, `steps` rỗng (Partially Observable vẫn có 1 bước `reveal`) |
| Robot xuất phát trên ô V | Partially Observable: IBS chỉ gồm các ô V, thường chỉ cần `rescue` đầu tiên |
| Bản đồ có vùng bị tường chia cắt mà **cả hai vùng đều có nạn nhân** (hoặc IBS có ô ở vùng không tới được nạn nhân) | **Vô nghiệm**: kế hoạch cố định không thể phục vụ mọi vị trí giả định. BFS duyệt hết không gian belief rồi failure, `no_solution`, `steps` rỗng |
| Nạn nhân bị O bao kín | Vô nghiệm tương tự |
| Pin không đủ cho vị trí xuất phát thật | Chuỗi vẫn tìm được; `execute` dừng khi hết pin, `no_solution`, giữ phần đã đi |

---

## 4. Việc phải làm ở các file khác

- **Không sửa** `core/`, `registry.py`, `routes.py`, frontend: `fog`, `reveal`, `output`, `set_fog`, `set_output` đã có trong hợp đồng và recorder.
- `data-contract.md` mục 8, điểm 10 ("bán kính nhìn... chốt ở đặc tả nhóm Complex Environment"): **đã chốt bán kính nhìn = 0** (mục 3.4).
- Cây thư mục giữ nguyên: `belief.py` (BeliefProblem, hai hàm dựng IBS, `execute`, `format` output), `and_or.py` (`SlipProblem`, 3 hàm mã giả, `format_plan`, `record_scenario`), `no_observation.py`, `partially_observable.py`.

---

## 5. Giới hạn (đã đo bằng bản thử khi viết đặc tả, không tối ưu theo yêu cầu)

Hai nhánh **không có `explored` / không tối ưu**, đúng mã giả và các bước, nên chậm khi quá lớn. Số đo thô trên máy thử:

| Thuật toán | Chạy nhanh (dưới 1 giây) | Chậm hoặc treo (hơn 20 giây) |
|---|---|---|
| **Belief (2 thuật toán)**, bản đồ trống | 4×4 tới 3 nạn nhân; 5×5 tới 2 nạn nhân; 6×6 1 nạn nhân | 5×5 với 3 nạn nhân (~17 giây); 6×6 với 2 nạn nhân (~9 giây), 3 nạn nhân trở lên và 10×10 hầu như treo |
| **Belief**, bản đồ có tường hoặc vô nghiệm | Bản nhỏ (4×4) | Bản từ 5×5 trở lên có tường và vô nghiệm: treo (phải duyệt hết không gian belief) |
| **AND-OR** | Bản đồ tới 6×6, pin khoảng 30 đến 40 | Pin 99 trên 6×6 trở lên, hoặc vô nghiệm trên bản đồ lớn |

Khi demo nên dùng **bản đồ nhỏ, ít nạn nhân, pin vừa phải** và nói rõ lúc trình bày (cùng lưu ý với IDS và RBFS). Server không có giới hạn thời gian nên giao diện sẽ kẹt ở "Đang chạy thuật toán…" nếu treo.

---

## 6. Các điểm đã chốt

1. **AND-OR:** nguồn không chắc chắn là **ô H bị trượt** (mục 2.1); kế hoạch phát lại là kịch bản **luôn trượt khi có thể**; kế hoạch đầy đủ nằm ở `output`.
2. **Belief:** robot biết bản đồ và nạn nhân nhưng **mất định vị**; state vật lý `(pos, victims)` không có pin; đụng tường thì đứng yên; mọi belief thử đủ 5 action.
3. **IBS:** Partially Observable = mọi ô cùng loại với ô xuất phát; No Observation = mọi ô robot đi vào được (cộng ô xuất phát).
4. **BFS dùng lại nguyên** `breadth_first_search` của `uninformed/bfs.py` cho cả hai thuật toán belief.
5. **Sương mù:** Partially Observable chỉ `reveal` ô xuất phát (1 bước ở đầu); No Observation không `reveal`; bán kính nhìn = 0.
6. **Pin** của hai thuật toán belief tính lúc ghi bước trên vị trí xuất phát thật (hết pin thì dừng, `no_solution`).
7. **Không tối ưu**, theo yêu cầu; giới hạn kích thước ở mục 5.