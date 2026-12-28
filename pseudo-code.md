# Mã giả của các thuật toán tìm kiếm

## 1. BFS (Breadth-First Search)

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

## 2. UCS (Uniform Cost Search)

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

## 3. DLS (Depth-Limited Search)

```
function DLS(problem, limit):
    return Recursive_DLS(Node(problem.initial_state), problem, limit)

function Recursive_DLS(node, problem, limit):
    if problem.is_goal(node.state): return solution(node)
    else if limit = 0: return cutoff    // chạm giới hạn
    else:
        cutoff_occurred ← false
        for each action in problem.actions(node.state):
            child ← child_node(problem, node, action)
            result ← Recursive_DLS(child, problem, limit - 1)
            if result = cutoff: cutoff_occurred ← true
            else if result ≠ failure: return result
        if cutoff_occurred: return cutoff
        else: return failure
```

## 4. IDS / IDDFS (Iterative Deepening Search)

```
function IDS(problem):
    for depth = 0 to ∞:
        result ← DLS(problem, depth)
        if result ≠ cutoff:
            return result
```

## 5. Greedy Best-First Search (GBFS)

> Chỉ có các bước, không có mã giả.

1. **B1:** Khởi tạo nút ban đầu.
2. **B2:** Khởi tạo `frontier` (priority queue xếp theo h(n) tăng dần), khởi tạo `explored`.
3. **B3:** Kiểm tra `frontier`: nếu `frontier = null` thì kết thúc thuật toán và kết luận **failure**.
4. **B4:** Chọn nút mở rộng: lấy nút có h(n) nhỏ nhất ra khỏi `frontier`.
5. **B5:** Kiểm tra mục tiêu: nếu nút được chọn là mục tiêu thì trả về đường đi từ đầu đến nút đó.
6. **B6:** Cập nhật `explored`.
7. **B7:** Sinh các nút kế tiếp.
8. **B8:** Kiểm tra và cập nhật `frontier`:
   - Nếu nút sinh ra chưa tồn tại trong `frontier` và `explored` thì đưa vào `frontier`.
   - Nếu trạng thái của nút sinh ra đã có trong `frontier` thì so sánh h(n) của nút vừa sinh với nút trong `frontier`. Nếu nút vừa sinh có h(n) tốt hơn thì thay thế nút cũ.
   - Nếu nút vừa sinh có trong `explored` thì bỏ qua, không cần quan tâm h(n).
9. **B9:** Lặp lại: quay lại B3 cho đến khi `frontier = null` hoặc tìm thấy mục tiêu.

## 6. A*

> Không có mã giả, cách hoạt động tương tự GBFS nhưng dùng:

```
f(n) = g(n) + h(n)
```

## 7. RBFS (Recursive Best-First Search)

> Chỉ có các bước, không có mã giả.

1. **B1:** Khởi tạo nút ban đầu.
2. **B2:** Thiết lập giới hạn tìm kiếm, gọi hàm đệ quy RBFS với nút ban đầu và `f_limit = ∞`.
3. **B3:** Kiểm tra mục tiêu: ...
4. **B4:** Sinh các nút kế tiếp: áp dụng hành động lên nút hiện tại để tạo ra các nút kế tiếp. Nếu không có nút con nào được sinh ra thì **failure**.
5. **B5:** Tính f(n) cho các nút con. Cập nhật giá trị đánh giá của nút con theo công thức:
   ```
   f[child] = max(f(child), f(hiện tại))
   ```
   Đảm bảo giá trị đánh giá không giảm khi đi sâu hơn trên cùng một nhánh tìm kiếm.
6. **B6:** Chọn nút tốt nhất: chọn nút có f(n) nhỏ nhất.
7. **B7:** Kiểm tra giới hạn tìm kiếm: nếu f(n) của nút tốt nhất lớn hơn `f_limit` thì dừng mở rộng nhánh hiện tại, quay lui.
8. **B8:** Xác định nhánh thay thế: tìm nút con có giá trị f(n) nhỏ thứ hai (f₂(n)).
9. **B9:** Tiếp tục tìm kiếm đệ quy: gọi lại RBFS trên nút con với giới hạn mới:
   ```
   f_limit_n = min(f_limit, f₂(n))
   ```
10. **B10:** Kiểm tra kết quả:
    - Nếu tìm thấy solution thì trả về và kết thúc.
    - Nếu không tìm thấy, cập nhật f(n) của nhánh vừa tìm kiếm bằng giá trị trả về, sau đó quay lại B6 để chọn nhánh tốt nhất tiếp theo.
11. **B11:** Lặp lại: tiếp tục đệ quy cho đến khi xác định được solution hoặc failure.

Hill-Climbing:

```
function HILL-CLIMBING(problem):
    current = problem.initial_state
    loop:
        neighbor = a highest-valued successor of current
        if VALUE(neighbor) <= VALUE(current): return current
        current = neighbor
```

Simulated Annealing:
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

Local Beam:
function LOCAL-BEAM-SEARCH(problem, k):
    states = k randomly generated states
    loop:
        if any state is a goal:
            return that state
        successors = all successors of all states
        if successors is empty:
            return failure
        states = the k best states from successors