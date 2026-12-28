# Đặc tả nhóm Uninformed Search: BFS, UCS, IDS

> Mô hình bài toán (state, actions, cost, goal) xem `algo-search-model.md`. Mã giả gốc xem `pseudo-code.md`. File này chỉ nói **mỗi mã giả ánh xạ vào code thế nào** và các lưu ý riêng.
> Thư mục: `backend/algorithms/uninformed/`. Mỗi thuật toán trả về **node đích** (solution) hoặc `None` (failure).

---

## 1. BFS (`bfs.py`)

**Mã giả bám theo:** mục 1 của `pseudo-code.md`.

```
function BFS(problem):
    node ← Node(problem.initial_state)
    if problem.is_goal(node.state): return solution(node)
    frontier ← Queue()                  // FIFO
    frontier.enqueue(node)
    explored ← {}
    while frontier is not empty:
        node ← frontier.dequeue()
        explored.add(node.state)
        for each action in problem.actions(node.state):
            child ← child_node(problem, node, action)
            if child.state not in explored and child not in frontier:
                if problem.is_goal(child.state): return solution(child)
                frontier.enqueue(child)
    return failure
```

| Mã giả | Code |
|---|---|
| `Queue()` FIFO | `collections.deque` |
| `child not in frontier` | `child.state not in frontier_states` (một `set` các state đang trong frontier, thêm khi enqueue, bỏ khi dequeue) |
| `explored` | `set` các state |
| `solution(node)` | Trả chính `node` đích |
| `failure` | Trả `None` |

**Đặc điểm khi chạy:**
- Kiểm tra đích **ngay lúc sinh node con** (đúng mã giả), không đợi lấy ra khỏi frontier.
- Tìm đường **ít hành động nhất**, **không quan tâm chi phí**, nên có thể đi xuyên ô H nếu ngắn hơn đường vòng. Đây là điểm để so với UCS khi demo.

---

## 2. UCS (`ucs.py`)

**Mã giả bám theo:** mục 2 của `pseudo-code.md`.

```
function UCS(problem):
    node ← Node(problem.initial_state, PATH_COST = 0)
    frontier ← PriorityQueue(ORDER BY PATH_COST)
    frontier.enqueue(node)
    explored ← {}
    while frontier is not empty:
        node ← frontier.dequeue()       // PATH_COST nhỏ nhất
        if problem.is_goal(node.state): return solution(node)
        explored.add(node.state)
        for each action in problem.actions(node.state):
            child ← child_node(problem, node, action)
            if child.state not in explored and child not in frontier:
                frontier.enqueue(child)
            else if child in frontier with higher PATH_COST:
                replace that frontier node with child
    return failure
```

| Mã giả | Code |
|---|---|
| `PriorityQueue(ORDER BY PATH_COST)` | `PriorityFrontier`, `priority = node.path_cost` |
| `child not in frontier` | `child.state not in frontier` |
| `child in frontier with higher PATH_COST` | `child.state in frontier and child.path_cost < frontier.priority_of(child.state)` |
| `replace that frontier node with child` | `frontier.add(child, child.path_cost)` (tự thay node cũ) |

**Đặc điểm khi chạy:**
- Kiểm tra đích **lúc lấy node ra khỏi frontier** (khác BFS), đây là điều kiện để UCS cho đường **chi phí nhỏ nhất**.
- Cùng `path_cost` thì node **vào frontier trước** được lấy trước, nên kết quả luôn giống nhau giữa các lần chạy.
- Chi phí cứu nạn nhân là 0, chi phí đi qua ô H cao, nên UCS **vòng qua ô H** khi đường vòng rẻ hơn.
- Nhánh `else if ... higher PATH_COST` vẫn viết đủ cho đúng mã giả, nhưng **không bao giờ chạy tới** (xem `algo-search-model.md`, mục 2). Nên ghi chú một dòng trong code để giảng viên hỏi thì giải thích được.

---

## 3. IDS (`ids.py`)

**Mã giả bám theo:** mục 3 (DLS) và mục 4 (IDS) của `pseudo-code.md`, **cộng 1 bổ sung** được đánh dấu bên dưới. **DLS không phải thuật toán hiển thị trên giao diện**, chỉ là hàm trong `ids.py` mà IDS gọi.

```
function IDS(problem):
    for depth = 0 to ∞:
        result ← DLS(problem, depth)
        if result ≠ cutoff:
            return result

function DLS(problem, limit):
    return Recursive_DLS(Node(problem.initial_state), problem, limit)

function Recursive_DLS(node, problem, limit):
    if problem.is_goal(node.state): return solution(node)
    else if limit = 0: return cutoff
    else:
        cutoff_occurred ← false
        for each action in problem.actions(node.state):
            child ← child_node(problem, node, action)
            if (pos, victims) of child is on the path from root to node: continue     // BỔ SUNG, ngoài mã giả
            result ← Recursive_DLS(child, problem, limit - 1)
            if result = cutoff: cutoff_occurred ← true
            else if result ≠ failure: return result
        if cutoff_occurred: return cutoff
        else: return failure
```

| Mã giả | Code |
|---|---|
| `for depth = 0 to ∞` | `for depth in itertools.count():` |
| `cutoff` | Hằng `CUTOFF = "cutoff"` |
| `failure` | `None` |
| `solution` | Node đích |
| Kết quả `IDS` | Node đích, hoặc `None` (failure) |

### Bổ sung ngoài mã giả: kiểm tra vòng lặp trong nhánh

- **Là gì:** bỏ qua `child` nếu cặp `(pos, victims)` của nó (bỏ phần `battery`) **đã xuất hiện trên đường từ gốc đến `node`**. Cài đặt: lần ngược `node.parent` (hoặc truyền một tập `on_path` xuống đệ quy).
- **Vì sao cần:** mã giả DLS không có `explored`, nên cùng một ô bị duyệt lặp rất nhiều lần, và trên bản đồ vô nghiệm hoặc pin lớn thời gian chạy tăng theo mũ đến mức treo.
- **Không làm mất lời giải:** quay lại cùng ô, cùng nạn nhân còn lại thì chỉ tốn thêm pin, nên mọi lời giải đều còn đường ngắn hơn không có vòng lặp.
- **Ghi chú trong code:** ghi rõ "bổ sung ngoài mã giả, để tránh treo".

**Đặc điểm khi chạy:**
- Tìm đường **ít hành động nhất** như BFS, nhưng duyệt theo chiều sâu nên **tốn thời gian lặp lại** các tầng nông.
- **Luôn dừng**: pin trong state làm độ sâu tối đa là `pin + số nạn nhân`; qua mức đó `DLS` không còn `cutoff` nên `IDS` trả failure.
- Vẫn là thuật toán chậm nhất nhóm, **nhạy với kích thước bản đồ và pin**: khi demo nên dùng bản đồ nhỏ, pin vừa phải.

---

## 4. Các điểm đã chốt

1. **IDS có kiểm tra vòng lặp trong nhánh** (mục 3), ghi chú rõ trong code là bổ sung ngoài mã giả.
2. Mọi thuật toán trong nhóm bám đúng mã giả ở `pseudo-code.md`, không thêm gì khác.
3. Giới hạn đã chốt (bản đồ tối đa 10×10, 5 nạn nhân, pin tối đa 99) vẫn có thể làm IDS (và RBFS) chạy rất lâu khi vô nghiệm hoặc pin lớn: khi demo nên dùng bản đồ nhỏ và pin vừa phải.