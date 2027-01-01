# Đặc tả nhóm CSP: phân công robot cứu nạn nhân

> Mã giả gốc: `csp.md`. File này nói cách áp vào project. Phạm vi hiện tại: **mô hình dùng chung** và **Backtracking + Forward Checking**. Backtracking thuần, AC-3, Min-conflicts do người phụ trách bổ sung.
> Thư mục: `backend/algorithms/csp/`. Dùng **mọi robot** (`robots`), tham số `hazard` không dùng.

## 1. Bài toán

Quyết định **robot nào cứu nạn nhân nào** trước khi robot xuất phát, sao cho mỗi robot đủ pin cho phần việc của mình.

| Thành phần | Định nghĩa |
|---|---|
| Biến X | Mỗi nạn nhân, theo thứ tự quét hàng |
| Miền D(v) | Các robot **một mình đến được v**: có đường và đủ pin. Giữ thứ tự R1, R2... |
| Ràng buộc C | Với mỗi robot: pin rẻ nhất để đi qua hết các nạn nhân được giao ≤ pin của robot |

- Một nạn nhân thuộc đúng một robot. Một robot có thể nhận nhiều nạn nhân hoặc không nhận ai.
- Không ràng buộc chia đều việc, không tối ưu tổng pin: lấy **nghiệm đầu tiên**.

## 2. Đường đi và pin

Dùng lại `TourProblem(grid, robot)` của `local/tour.py` (mỗi robot một đối tượng), **không sửa file đó**.

- Đường giữa hai điểm: đường rẻ nhất (E, V = 1; H = 5). Không qua O. Không qua H nếu robot thiếu năng lực.
- Chi phí của một nhóm nạn nhân: thử mọi thứ tự ghé (tối đa 5! = 120), lấy `total` nhỏ nhất. Đi một chiều, không quay về.
- Không có đường thì `total` rất lớn (`UNREACHABLE`), nên tự vượt pin.
- Thêm nạn nhân vào nhóm không bao giờ làm chi phí giảm. Vì vậy robot đã không nhận thêm được v thì về sau cũng không, Forward Checking gạch đi là an toàn.

## 3. `csp_model.py` (dùng chung)

| Thành phần | Vai trò |
|---|---|
| `variables` | Danh sách nạn nhân |
| `domains` | `{nạn nhân: [robot id]}` như mục 1 |
| `best_order(robot_id, victims)` | Thứ tự ghé rẻ nhất và chi phí |
| `is_consistent(var, value, assignment)` | Robot `value` còn đủ pin nếu nhận thêm `var` |

## 4. `forward_checking.py`

Ba hàm `backtracking_search`, `backtrack`, `inference` bám mã giả "Backtracking + Forward Checking".

| Mã giả | Cách làm |
|---|---|
| `SELECT-UNASSIGNED-VARIABLE` | Nạn nhân chưa gán đầu tiên theo thứ tự |
| `ORDER-DOMAIN-VALUES` | Theo thứ tự R1, R2... |
| `INFERENCE` | Với mỗi nạn nhân chưa gán, gạch robot vừa giao nếu không còn đủ pin để nhận thêm. Miền nào rỗng thì `failure` |
| `add inferences` | Lưu các miền đã thu hẹp (không phải gán thêm biến) |
| `remove {var = value} and inferences` | Bỏ phép gán, khôi phục miền như trước đó |

Không dùng heuristic chọn biến hay chọn giá trị (MRV, LCV).

## 5. `run()` và ghi bước

1. Dựng mô hình. Có miền rỗng ngay từ đầu thì failure.
2. Chạy `backtracking_search`.
3. Có nghiệm: lần lượt R1, R2..., mỗi robot đi theo `best_order` của phần mình (`TourProblem.record`).
4. Vô nghiệm: trả `False`, **không robot nào di chuyển**.

- `id = "forward_checking"`, `name = "Backtracking + Forward Checking"`, `group = "csp"`.
- Robot đi ngang nạn nhân của robot khác thì không cứu.
- Các robot đi tuần tự và không cản nhau.

## 6. Bảng "Chi tiết thực thi"

Gồm miền ban đầu, bảng trace và phân công cuối cùng.

```
Miền ban đầu: A={R1,R2}, B={R1,R2}, C={R2}
Var | Value | Forward Checking | Result
A | R1 | B={R1,R2}, C={R2} | Đi tiếp
B | R1 | C={R2} | Đi tiếp
C | R2 | (hết biến) | Solution
Phân công: R1: A, B; R2: C
```

Nạn nhân được đặt tên A, B, C... theo thứ tự biến, có dòng chú thích tọa độ. Miền rỗng ghi `∅`, kết quả `Backtrack`. Vô nghiệm thì dòng cuối là `Không có phân công hợp lệ`.

## 7. Trường hợp biên

| Tình huống | Kết quả |
|---|---|
| 0 nạn nhân | `solved`, không có bước |
| Nạn nhân không robot nào đến được | `no_solution`, bảng ghi miền rỗng |
| Mỗi nạn nhân cứu được riêng lẻ nhưng không đủ robot/pin cho tất cả | Backtrack hết, `no_solution` |
| Chỉ có 1 robot | Vẫn chạy, miền chỉ gồm R1 |