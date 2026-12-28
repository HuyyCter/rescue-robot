# Project Overview: Robot Tìm Kiếm Nạn Nhân – Đồ án cuối kỳ môn Trí tuệ nhân tạo

> File này là **context tổng quan** của project, dùng để làm việc với các AI khác / các phiên làm việc khác. Mục đánh dấu *(đề xuất)* là ý của AI, chưa chốt. Các tính năng, kiến trúc chi tiết, đặc tả từng nhóm thuật toán sẽ viết thành file riêng sau.

---

## 1. Bối cảnh

- Môn học: **Trí tuệ nhân tạo (Artificial Intelligence)**.
- Hình thức: **project cuối kỳ làm theo nhóm**. Đề tài: **T3 – Robot tìm kiếm nạn nhân**.
- Mô tả đề: Robot tự động di chuyển trong khu vực xảy ra sự cố để tìm kiếm nạn nhân, tránh vật cản và lựa chọn tuyến đường an toàn.
- Sản phẩm theo đề: **mô phỏng robot tìm kiếm nạn nhân trên bản đồ có các khu vực nguy hiểm, vật cản và nhiều mục tiêu.**
- Người dùng ứng dụng: các thành viên trong nhóm và **giảng viên** (giảng viên tự setup bản đồ, chọn thuật toán, chạy thử).
- **Phạm vi môn học:** KHÔNG có Machine Learning / Deep Learning. Chỉ gồm các **thuật toán tìm kiếm cổ điển (Searching Algorithms)**.
- Project này **tái sử dụng nền tảng kiến trúc** của đồ án cá nhân "Robot Hút Bụi" (Flask + registry tự quét thuật toán + recorder ghi bước + frontend phát lại), nhưng **đổi bài toán** nên một số phần phải sửa (xem mục 7).

---

## 2. Yêu cầu bắt buộc của đề

Đề yêu cầu dùng **cả 6 nhóm thuật toán**, mỗi nhóm có ứng dụng cụ thể:

| Nhóm thuật toán | Ứng dụng theo đề |
|---|---|
| Uninformed Search | Tìm đường đến các vị trí cần kiểm tra |
| Informed Search | A* tìm đường đến vị trí có khả năng có nạn nhân |
| Local Search | Tối ưu thứ tự các khu vực cần tìm kiếm |
| Constraint Satisfaction | Phân công robot theo năng lực, pin và nhiệm vụ |
| Complex Environment Search | Tìm kiếm trong môi trường chưa biết, có vật cản và thay đổi |
| Adversarial Search | Mô phỏng agent đối kháng hoặc tác nhân gây cản trở trong môi trường giả lập |

**Quy ước của nhóm:** mỗi nhóm dùng **3 thuật toán** → tổng **18 thuật toán**.

---

## 3. Danh sách thuật toán

### 3.1. Uninformed Search (chọn 3 trong 5)
Các thuật toán đã học: BFS, DFS, UCS, DLS, IDS.

| Thuật toán | Lý do chọn |
|---|---|
| **BFS** | Mốc so sánh, tìm đường ít bước nhất |
| **UCS** | Tính chi phí đường đi, né được khu vực nguy hiểm (chi phí cao), hợp trực tiếp với đề |
| **IDS** | Duyệt sâu nhưng vẫn đảm bảo có lời giải |

> Nếu muốn demo khác biệt rõ hơn có thể đổi IDS thành DFS (đường đi ngoằn ngoèo, dễ thấy khác BFS). Chưa đổi, chờ nhóm quyết.

### 3.2. Informed Search
- **Greedy Best-First Search**
- **A\*** (không dùng Weighted A*)
- **Recursive Best-First Search (RBFS)**

### 3.3. Local Search
- **Hill-climbing search**
- **Local beam search**
- **Simulated annealing**

### 3.4. Searching in Complex Environments
- **AND-OR search**
- **Searching with no observation**
- **Searching for partially observable problems**

(Online search **không nằm trong chương trình học** → không làm.)

### 3.5. Constraint Satisfaction Problems (CSP)
Core thiết kế để **hỗ trợ đủ 4**, cuối cùng nhóm chọn 3 (nếu bỏ 1 cái thì 3 cái còn lại vẫn chạy bình thường):
- **Backtracking search**
- **Forward checking**
- **Arc consistency algorithm**
- **Min-conflicts algorithm**

> Chưa chốt 3 cái cuối cùng vì chưa học hết.

### 3.6. Adversarial Search
- **Minimax**
- **Alpha-Beta**
- **Expectimax**

---

## 4. Công nghệ & môi trường phát triển

| Hạng mục | Lựa chọn |
|---|---|
| Backend (thuật toán) | **Python + Flask** |
| Frontend (giao diện + animation) | **HTML + CSS + JavaScript** |
| Editor | **Visual Studio Code** |
| Package manager | **uv** |

- **Backend:** implement thuật toán, chỉ tập trung core logic, tách biệt hoàn toàn với giao diện.
- **Frontend:** vẽ giao diện và chạy animation.
- Không phải ứng dụng Terminal. Bắt buộc có **giao diện hoàn chỉnh**.

---

## 5. Nội dung ứng dụng

Ứng dụng **mô phỏng robot cứu hộ** hoạt động trên một **bản đồ dạng lưới ô vuông** sau sự cố.

### 5.1. Mô hình bản đồ
Mỗi ô có đúng **1 trong 4 loại** *(đề xuất)*:

| Ký hiệu | Tên | Ý nghĩa |
|---|---|---|
| **E** | Empty | Đất trống, đi được, chi phí di chuyển **1** |
| **O** | Obstacle | Vật cản, robot **không thể đi vào** |
| **H** | Hazard | Khu vực nguy hiểm: **đi được nhưng chi phí cao** (ví dụ 5) |
| **V** | Victim | Nạn nhân. Robot đến đó thì **cứu** (nạn nhân được giải cứu) |

Khu vực nguy hiểm có chi phí cao để UCS và A* cho kết quả khác BFS, thể hiện được "lựa chọn tuyến đường an toàn" của đề.

### 5.2. Robot *(đề xuất)*
- **Nhiều robot** và **nhiều nạn nhân** trên cùng bản đồ. Lý do: nhóm CSP trong đề là "phân công robot theo năng lực, pin và nhiệm vụ", cần ít nhất 2 robot thì phân công mới có nghĩa.
- Mỗi robot có **icon và id riêng**, và các thuộc tính như **pin**, **năng lực** (chi tiết thuộc tính chốt ở file đặc tả CSP).
- Robot di chuyển 4 hướng (lên, xuống, trái, phải), thực hiện hành động (đi, cứu) kèm animation.

### 5.3. Cách các nhóm thuật toán áp dụng *(đề xuất, tóm tắt, chi tiết ở file riêng)*

| Nhóm | Vai trò trong bài toán |
|---|---|
| Uninformed, Informed | Tìm đường đi cho robot đến nạn nhân / vị trí cần kiểm tra |
| Local Search | Tối ưu **thứ tự** các nạn nhân / khu vực mà robot sẽ ghé |
| CSP | **Phân công**: robot nào cứu nạn nhân nào, thỏa ràng buộc về pin và năng lực |
| Complex Environment | Môi trường **sương mù**: robot chỉ thấy các ô trong tầm nhìn (no observation: không thấy gì, partially observable: thấy trong bán kính nhỏ quanh robot). AND-OR xử lý hành động có kết quả không chắc chắn |
| Adversarial | Một **tác nhân hiểm họa** (ví dụ lửa lan, sập đổ) di chuyển trên bản đồ để cản robot. Minimax / Alpha-Beta coi hiểm họa là đối thủ tối ưu, Expectimax coi hiểm họa hành động ngẫu nhiên |

> Mỗi nhóm có thể mô hình hóa trạng thái khác nhau, nên **không ép mọi thuật toán theo một mô hình bài toán chung**.

---

## 6. Tính năng của ứng dụng

Giữ nguyên tinh thần đồ án cá nhân, đổi theo bài toán mới:

### 6.1. Setup bản đồ
- Chọn **số hàng, số cột** tự do, có **giới hạn tối đa** (chốt khi làm).
- Tự chỉnh từng ô: E / O / H / V.
- Đặt **vị trí xuất phát của các robot** và thuộc tính của chúng.
- Hiển thị dạng ô vuông, mỗi ô thể hiện rõ loại ô.

### 6.2. Chọn thuật toán và chạy
- Chọn **1 thuật toán** tại một thời điểm, danh sách chia theo 6 nhóm.
- Nút **Run** chạy thuật toán trên bản đồ đã setup, robot di chuyển có animation.

### 6.3. Điều khiển phát lại
- Chỉnh tốc độ, **Pause / Resume**, **Next**, **Previous** (lùi đúng 1 bước).
- Backend chạy thuật toán **một lần**, trả về chuỗi bước; frontend chỉ phát lại.

---

## 7. Khác biệt so với đồ án cá nhân Robot Hút Bụi

| Hạng mục | Robot Hút Bụi | Robot Tìm Nạn Nhân |
|---|---|---|
| Loại ô | C / D / O | E / O / H / V |
| Số robot | 1 | Nhiều *(đề xuất)* |
| Mục tiêu | Dọn sạch mọi ô Dirty | Cứu nạn nhân (chi tiết theo từng nhóm thuật toán) |
| Chi phí di chuyển | Mọi bước đều 1 | Ô H đắt hơn |
| Loại bước (`steps`) | `move`, `clean` | `move`, `rescue`, kèm **`robot_id`** |
| Nhóm thuật toán | Học dần theo buổi | Đủ 6 nhóm × 3 thuật toán |

**Phần giữ nguyên:** tách Backend/Frontend, `registry` tự quét thuật toán, `recorder` ghi bước, frontend phát lại (Next/Previous/Pause/tốc độ), nguyên tắc "thêm file mới, không sửa cái cũ".

**Phần phải sửa:** `grid.py` (loại ô mới, chi phí ô), `recorder.py` (thêm `robot_id`, bước `rescue`), data contract (request có danh sách robot, step có `robot_id`), `problem.py` (state và heuristic theo bài toán mới), frontend (vẽ nhiều robot, ô H/V).

---

## 8. Yêu cầu về kiến trúc & chất lượng code

1. **Thêm thuật toán mới phải dễ.** Chỉ cần lo logic Python, không đắn đo animation/giao diện.
2. **Tích hợp dễ dàng.** Thuật toán mới tự hiện lên giao diện, không sửa nhiều chỗ.
3. **Tách module rõ ràng**, không phụ thuộc chặt vào nhau.
4. **Tách Backend và Frontend hoàn toàn.**
5. **Không over-engineering.** Viết đủ, đúng yêu cầu.
6. Code đơn giản, đúng trình độ sinh viên, dễ giải thích với giảng viên.

---

## 9. Cách làm việc với AI cho project này

- AI hỗ trợ viết logic Python và tích hợp vào hệ thống có sẵn, **không đụng vào animation/giao diện** nếu không cần.
- Chỉ làm đúng những gì được yêu cầu. Có ý tưởng khác thì **đề xuất trước**, được đồng ý mới làm.

---

## 10. Các điểm chưa chốt

- Giới hạn kích thước bản đồ tối đa.
- Thuộc tính cụ thể của robot (pin, năng lực nghĩa là gì) và chi phí của ô H.
- Mục tiêu cụ thể của từng nhóm thuật toán và cách mô hình hóa trạng thái (đặc biệt Local Search, CSP, Complex Environment, Adversarial).
- Bán kính tầm nhìn và cách "thay đổi" của môi trường trong nhóm Complex Environment.
- 3 thuật toán CSP cuối cùng (trong 4).
- Uninformed: giữ IDS hay đổi sang DFS.

## 11. Các file chi tiết sẽ viết sau

- Danh sách chức năng (feature overview)
- Giao diện (UI overview)
- Cấu trúc thư mục (project structure)
- Hợp đồng dữ liệu Backend ↔ Frontend (data contract)
- Đặc tả từng nhóm thuật toán áp dụng vào bài toán cứu hộ