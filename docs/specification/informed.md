# Đặc tả nhóm Informed Search: Greedy Best-First, A*, RBFS

> Mô hình bài toán xem `algo-search-model.md`. Mã giả/các bước gốc xem `pseudo-code.md`. Greedy và RBFS trong `pseudo-code.md` **chỉ có các bước**, A* chỉ có công thức; phần "mã giả suy ra" dưới đây là **dịch từ các bước đó**, không thêm gì ngoài.
> Thư mục: `backend/algorithms/informed/`. Mỗi thuật toán trả về **node đích** hoặc `None` (failure).

---

## 1. Heuristic `h(state)` (trong `problem.py`)

```
k ← số nạn nhân còn lại (len(victims))
nếu k = 0: h = 0
ngược lại: h = (khoảng cách Manhattan từ robot đến nạn nhân gần nhất) + (k − 1)
```

Khoảng cách Manhattan `|r1 − r2| + |c1 − c2|`.

**Vì sao chọn công thức này:**
- **Không bao giờ đánh giá quá cao** (admissible): mỗi bước đi tốn ít nhất 1 pin, Manhattan là số bước tối thiểu bỏ qua vật cản; sau nạn nhân gần nhất, robot còn phải đến thêm `k − 1` ô khác nhau, mỗi ô cách nhau ít nhất 1 bước.
- **Nhất quán** (consistent): vì vậy A* bỏ qua state đã vào `explored` mà vẫn ra đường tối ưu.
- Công thức cũ "số ô còn lại" của đồ án Hút Bụi **không dùng được** ở đây: cứu nạn nhân tốn 0 pin nên đánh giá `k` có thể cao hơn chi phí thật.
- Bỏ qua ô H và vật cản nên đơn giản, đúng trình độ, đủ để A* chạy nhanh hơn UCS.

---

## 2. Greedy Best-First Search (`greedy_best_first.py`)

**Các bước bám theo:** mục 5 của `pseudo-code.md` (B1 đến B9).

**Mã giả suy ra từ các bước:**
```
function GBFS(problem):
    node ← Node(problem.initial_state)                         // B1
    frontier ← PriorityQueue(ORDER BY h)                       // B2
    frontier.enqueue(node)
    explored ← {}
    while frontier is not empty:                               // B3, B9
        node ← frontier.dequeue()                              // B4: h nhỏ nhất
        if problem.is_goal(node.state): return solution(node)  // B5
        explored.add(node.state)                               // B6
        for each action in problem.actions(node.state):        // B7
            child ← child_node(problem, node, action)
            if child.state not in frontier and not in explored:           // B8
                frontier.enqueue(child)
            else if child.state in frontier:
                if h(child) < h(node in frontier with same state):
                    replace that frontier node with child
            // child.state in explored: bỏ qua
    return failure                                             // B3
```

| Bước | Code |
|---|---|
| Frontier ưu tiên theo `h(n)` | `PriorityFrontier`, `priority = problem.heuristic(node.state)` |
| Kiểm tra mục tiêu ở B5 | **Lúc lấy node ra** khỏi frontier (không phải lúc sinh) |
| B8 "đã trong `frontier`, so `h`" | `child.state in frontier and h(child) < frontier.priority_of(child.state)` rồi `frontier.add(child, h)` |

**Đặc điểm khi chạy:**
- Chỉ nhìn `h`, **không tính chi phí đã đi**, nên chạy nhanh nhưng **đường tìm được có thể không rẻ nhất** (có thể đi xuyên ô H). Dùng để so với A*.
- Nhánh thay node trong frontier **không bao giờ chạy tới** vì `h` chỉ phụ thuộc state (xem `algo-search-model.md`). Vẫn giữ đúng bước B8.

---

## 3. A* (`a_star.py`)

**Bám theo:** mục 6 của `pseudo-code.md`: *cách hoạt động tương tự GBFS nhưng dùng `f(n) = g(n) + h(n)`*.

Giống hệt mã giả Greedy ở mục 2, chỉ đổi **độ ưu tiên**:

| Thành phần | Greedy | A* |
|---|---|---|
| Độ ưu tiên (`priority`) | `h(n)` | `f(n) = g(n) + h(n)` |
| `g(n)` | không dùng | `node.path_cost` |
| Điều kiện thay node trong frontier (B8) | `h(child) <` của node cũ | `f(child) <` của node cũ |

**Đặc điểm khi chạy:**
- Kiểm tra đích lúc lấy node ra, giống Greedy và UCS.
- Với heuristic ở mục 1 (nhất quán), A* cho đường **chi phí nhỏ nhất**, bằng UCS nhưng **duyệt ít node hơn**.
- Thứ tự duyệt và hòa điểm xử lý như UCS: `f` bằng nhau thì node vào frontier trước được lấy trước.
- Nhánh thay node cũng không bao giờ chạy tới, vì `g` và `h` đều xác định theo state.

---

## 4. RBFS (`rbfs.py`)

**Các bước bám theo:** mục 7 của `pseudo-code.md` (B1 đến B11). B3 trong tài liệu để dấu `...`, mình hiểu là **kiểm tra node hiện tại có phải đích không** (cùng B5 của Greedy). Nếu cô dạy khác thì sửa theo cô.

**Mã giả suy ra từ các bước:**
```
function RBFS_Search(problem):
    root ← Node(problem.initial_state)                         // B1
    root.f ← h(root.state)
    result, _ ← RBFS(problem, root, ∞)                         // B2
    return result

function RBFS(problem, node, f_limit):
    if problem.is_goal(node.state): return (solution(node), f_limit)     // B3
    children ← [child_node(problem, node, a) for a in problem.actions(node.state)]   // B4
    if children is empty: return (failure, ∞)                             // B4
    for each child in children:                                           // B5
        child.f ← max(child.path_cost + h(child.state), node.f)
    loop:
        best ← child in children with the lowest f                        // B6
        if best.f > f_limit or best.f = ∞: return (failure, best.f)       // B7 (+ BỔ SUNG f = ∞)
        alt ← the second-lowest f among children (∞ if only one child)    // B8
        result, best.f ← RBFS(problem, best, min(f_limit, alt))           // B9
        if result ≠ failure: return (result, best.f)                      // B10
        // không tìm được: best.f đã được cập nhật, quay lại chọn best mới (B6)
```

| Bước | Code |
|---|---|
| `f_limit = ∞` | `math.inf` |
| `f[child] = max(f(child), f(hiện tại))` | Gán thuộc tính `child.f` ngay trong `rbfs.py` (không sửa lớp `Node`) |
| Hai giá trị trả về `(result, f)` | Trả về tuple; `failure` là `None` |
| B6 chọn nút `f` nhỏ nhất | Chọn theo `f`; `f` bằng nhau thì lấy nút **sinh ra trước** (thứ tự `actions`) |
| B8 `f₂` | `f` nhỏ thứ hai trong danh sách `children` |

### Bổ sung ngoài các bước: `best.f = ∞` ở B7 (chống lặp vô hạn)

Nếu `best.f` bằng ∞ (mọi nhánh con đều bế tắc) và `f_limit` cũng là ∞ thì điều kiện gốc `best.f > f_limit` là **sai**, vòng lặp sẽ gọi lại đúng nhánh bế tắc đó mãi mãi trên bản đồ vô nghiệm. Vì vậy điều kiện B7 viết là:

```
if best.f > f_limit or best.f = ∞: return (failure, best.f)
```

Đây là cùng ý với B4 ("không có nút con thì failure"), chỉ áp dụng khi `f = ∞`, không đổi hành vi ở các trường hợp còn lại. Ghi chú rõ trong code là bổ sung ngoài các bước.

**Đặc điểm khi chạy:**
- Chỉ giữ **đường đang đi** trong bộ nhớ, đổi lại **mở rộng lại nhiều node**, nên chậm hơn A* trên bản đồ có nhiều đường đi gần bằng nhau.
- **Luôn dừng** nhờ pin trong state (cây hữu hạn).
- Với `h` nhất quán, RBFS cũng cho đường chi phí nhỏ nhất như A*.
- Không có `explored`, nên cùng một state có thể bị duyệt lặp. Giống IDS, **nhạy với kích thước bản đồ**.

---

## 5. Các điểm đã chốt

1. **Heuristic** `h = khoảng cách Manhattan đến nạn nhân gần nhất + (số nạn nhân còn lại − 1)`.
2. **RBFS có thêm `best.f = ∞` ở B7**, ghi chú rõ trong code là bổ sung ngoài các bước.
3. Greedy, A*, RBFS đều bám theo các bước/công thức trong `pseudo-code.md`; phần chưa có mã giả được suy ra từ chính các bước đó.