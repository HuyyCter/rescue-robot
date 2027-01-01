File mô tả mã giả và chạy tay các thuật toán thuộc nhóm CSP.

# Backtracking thuần
## Mã giả

```
function BACKTRACKING-SEARCH(csp) returns a solution, or failure
    return BACKTRACK({}, csp)

function BACKTRACK(assignment, csp) returns a solution, or failure
    if assignment is complete then return assignment
    var ← SELECT-UNASSIGNED-VARIABLE(csp)
    for each value in ORDER-DOMAIN-VALUES(var, assignment, csp) do
        if value is consistent with assignment then
            add {var = value} to assignment
            result ← BACKTRACK(assignment, csp)
            if result ≠ failure then
                return result
            remove {var = value} from assignment
    return failure
```

## Chạy tay

X = {WA, Q, NT}
D = {Red, Green}
C = {WA != NT, NT != Q}

| Var | Value | A (Assignment) | Result |
|---|---|---|---|
| – | – | {} | Khởi tạo |
| WA | Red | {WA=R} | Consistent (WA chưa có ai kề được gán) |
| Q | Green | {WA=R, Q=G} | Consistent (Q không kề WA) |
| NT | Red | {WA=R, Q=G} | Inconsistent (vi phạm WA ≠ NT), không thêm vào A |
| NT | Green | {WA=R, Q=G} | Inconsistent (vi phạm NT ≠ Q), không thêm vào A |
| NT | – | {WA=R, Q=G} | NT hết giá trị → trả về failure → **Backtrack**, xóa Q=G |
| Q | Red | {WA=R, Q=R} | Consistent (giá trị tiếp theo của Q) |
| NT | Red | {WA=R, Q=R} | Inconsistent (vi phạm WA ≠ NT) |
| NT | Green | {WA=R, Q=R, NT=G} | Consistent, đủ 3 biến → **Solution** |

**Nghiệm: {WA=Red, Q=Red, NT=Green}**

**Cách đọc đoạn quay lui**
- NT đang nằm giữa hai "người hàng xóm" WA và Q. WA=R cấm Red, Q=G cấm Green, nên NT không còn màu nào.
- Đây là lúc vòng `for` của NT chạy hết mà không `return` được gì, nên hàm trả về `failure`.
- Hàm `BACKTRACK` của Q nhận `failure`, chạy dòng `remove {var = value} from assignment` (xóa Q=G), rồi vòng `for` của Q sang giá trị kế tiếp là Red.

# Backtracking + Forward Checking
## Mã giả

```
function BACKTRACKING-SEARCH(csp) returns a solution, or failure
    return BACKTRACK({}, csp)

function BACKTRACK(assignment, csp) returns a solution, or failure
    if assignment is complete then return assignment
    var ← SELECT-UNASSIGNED-VARIABLE(csp)
    for each value in ORDER-DOMAIN-VALUES(var, assignment, csp) do
        if value is consistent with assignment then
            add {var = value} to assignment
            inferences ← INFERENCE(csp, var, value)
            if inferences ≠ failure then
                add inferences to assignment
                result ← BACKTRACK(assignment, csp)
                if result ≠ failure then
                    return result
            remove {var = value} and inferences from assignment
    return failure
```

## Chạy tay

X = {WA, NT, Q, SA, NSW, V, T}
D = {Red, Green, Blue}
C = {WA != NT, WA != SA, NT != SA, NT != Q, SA != Q, SA != NSW, SA != V, Q != NSW, NSW != V, T ở cách biệt nên màu nào cũng được}

| Var | Value | Forward Checking | Result |
|---|---|---|---|
| WA | Red | NT={G,B}, Q={R,G,B}, SA={G,B}, NSW={R,G,B}, V={R,G,B}, T={R,G,B} | Đi tiếp |
| NT | Blue | Q={R,G}, SA={G}, NSW={R,G,B}, V={R,G,B}, T={R,G,B} | Đi tiếp |
| Q | Green | SA=**∅**, NSW={R,B}, V={R,G,B}, T={R,G,B} | **Backtrack** |
| Q | Red | SA={G}, NSW={G,B}, V={R,G,B}, T={R,G,B} | Đi tiếp |
| SA | Green | NSW={B}, V={R,B}, T={R,G,B} | Đi tiếp |
| NSW | Blue | V={R}, T={R,G,B} | Đi tiếp |
| V | Red | T={R,G,B} | Đi tiếp |
| T | Red | (hết biến) | **Solution** |

**Nghiệm:** WA=Red, NT=Blue, Q=Red, SA=Green, NSW=Blue, V=Red, T=Red.

# Backtracking + Arc Consistency - 3
## Mã giả

```
function AC-3(csp) returns the CSP, possibly with reduced domains
    inputs: csp, a binary CSP with variables {X1, X2, ..., Xn}
    local variables: queue, a queue of arcs, initially all the arcs in csp
    while queue is not empty do
        (Xi, Xj) ← REMOVE-FIRST(queue)
        if RM-INCONSISTENT-VALUES(Xi, Xj) then
            for each Xk in NEIGHBORS[Xi] do
                add (Xk, Xi) to queue

function RM-INCONSISTENT-VALUES(Xi, Xj) returns true iff remove a value
    removed ← false
    for each x in DOMAIN[Xi] do
        if no value y in DOMAIN[Xj] allows (x, y) to satisfy constraint(Xi, Xj)
            then delete x from DOMAIN[Xi]; removed ← true
    return removed
```

## Chạy tay

X = {A, B, C}
D = {1, 2, 3, 4, 5}
C = {A < B, B < C}

B1 (Khởi tạo hàng đợi): Q = {(A, B), (B, A), (B, C), (C, B)}
B2: Loop
- Cung (A, B):
    + C1: A < B:
        A = 1 => TMRB
        A = 2 => TMRB
        A = 3 => TMRB
        A = 4 => TMRB
        A = 5 => không TMRB
        => D(A) = {1, 2, 3, 4} => Q = Q U {(C, A)}
- Cung (B, A):
    + C1: A < B:
        B = 1 => không TMRB
        B = 2 => TMRB
        B = 3 => TMRB
        B = 4 => TMRB
        B = 5 => TMRB
        => D(B) = {2, 3, 4, 5} => Q = Q U {(A, B)}
- Cung (B, C):
    + C2: B < C:
        B = 2 => TMRB
        B = 3 => TMRB
        B = 4 => TMRB
        B = 5 => không TMRB
        => D(B) = {2, 3, 4} => Q = Q
- Cung (C, B):
    + C2: B < C:
        C = 1 => không TMRB
        C = 2 => không TMRB
        C = 3 => TMRB
        C = 4 => TMRB
        C = 5 => TMRB
        => D(C) = {3, 4, 5} => Q = Q U {(A, C), (B, C)}

Hiện tại: Q = {(C, A), (A, B), (A, C), (B, C)}
- Cung (C, A):
    + Không có ràng buộc
        => Domain không thay đổi
- Cung (A, B):
    + C1: A < B:
        A = 1 => TMRB
        A = 2 => TMRB
        A = 3 => TMRB
        A = 4 => không TMRB
        => D(A) = {1, 2, 3} => Q = Q U {(B, A), (C, A)}
- Cung (A, C):
    + Không có ràng buộc
        => Domain không thay đổi
- Cung (B, C):
    + C2: B < C:
        B = 2 => TMRB
        B = 3 => TMRB
        B = 4 => TMRB
        => Domain không thay đổi

Hiện tại: Q = {(B, A), (C, A)}
- Cung (B, A):
    + C1: A < B:
        A = 1 => TMRB
        A = 2 => TMRB
        A = 3 => TMRB
        => Domain không thay đổi
- Cung (C, A):
    + Không có ràng buộc
        => Domain không thay đổi

Solution: D(A) = {1, 2, 3}; D(B) = {2, 3, 4}; D(C) = {3, 4, 5}
