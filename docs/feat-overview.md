# Danh sách module chức năng & tiêu chí chấp nhận: Robot Tìm Kiếm Nạn Nhân

> Mỗi user story (US) có **AC** (tiêu chí chấp nhận) ngay bên dưới: AC đúng hết thì US coi như xong. Các giá trị chưa chốt (kích thước tối đa, chi phí cụ thể) ghi là *(chốt khi làm)*.

---

## Các điểm đã chốt

1. **Thuộc tính robot:** chỉ có **pin** (số nguyên) và **năng lực** (một cờ: được / không được vào ô H). Không thêm thuộc tính khác.
2. **Nhiều robot:** các nhóm thuật toán không phải CSP dùng **robot đầu tiên** để cứu lần lượt các nạn nhân. Nhiều robot chỉ phát huy ở **CSP** và **Adversarial**.
3. **Nạn nhân giống nhau:** không có mức độ nghiêm trọng, mỗi nạn nhân là 1 nhiệm vụ.
4. Các bước (`steps`) chạy **tuần tự**, mỗi bước thuộc **đúng 1 robot** (có `robot_id`). Vì vậy Next/Previous vẫn là 1 bước = 1 hành động của 1 robot.
5. **Pin:** mỗi bước `move` trừ pin của robot bằng chi phí của ô đích (E = 1, H = 5). Robot không đủ pin thì không đi tiếp được. **Cứu nạn nhân không tốn pin.**
6. **Hiển thị pin:** khi phát lại, giao diện hiện pin còn lại của từng robot; backend trả pin sau mỗi bước.
7. **Giới hạn:** bản đồ tối đa **10×10**, tối đa **5 nạn nhân**, pin nhập từ 1 đến 99. IDS và RBFS có thể chạy rất lâu khi bản đồ lớn, pin lớn hoặc vô nghiệm: lưu ý khi trình bày.
8. **Bảng "Chi tiết thực thi"** (output panel) giữ từ đồ án Hút Bụi: hiện văn bản mô tả các bước, thuật toán có thể gắn văn bản riêng.
9. **Xóa robot** thì các robot còn lại được đánh lại id liên tục.

---

## M1. Thiết lập bản đồ (Map Setup)

### US1.1: Chọn số hàng và số cột
- Có ô nhập số hàng và số cột; mỗi giá trị là số nguyên từ 1 đến **10**.
- Bấm **Tạo lưới** thì bản đồ được tạo đúng kích thước, mọi ô mặc định là **E**.
- Nhập vượt giới hạn thì bị chặn (không tạo lưới) và có thông báo ngắn.
- Tạo lưới mới thì bản đồ cũ, robot và tác nhân hiểm họa đã đặt bị xóa.

### US1.2: Đổi loại từng ô
- Có bộ chọn loại ô gồm **E / O / H / V**.
- Chọn một loại rồi click vào ô thì ô đó đổi sang loại đã chọn và hiển thị ngay.
- Click vào ô đang có robot rồi đổi sang **O** thì không được phép (robot không thể đứng trên vật cản).
- Bản đồ có tối đa **5 nạn nhân**: đổi thêm ô sang **V** khi đã đủ 5 thì bị chặn và có thông báo ngắn.
- Chỉ chỉnh được khi ở chế độ Setup (khóa khi đang chạy/phát lại).

### US1.3: Hiển thị bản đồ
- Bản đồ là các ô vuông, căn giữa vùng hiển thị, kích thước ô tự co giãn cho vừa vùng.
- Mỗi ô hiện **ký hiệu** (E/O/H/V) ở giữa ô.
- 4 loại ô phân biệt được bằng độ đậm nhạt, họa tiết và ký hiệu, không chỉ dựa vào màu.

### US1.4: Đặt robot
- Có chế độ đặt robot; click vào một ô không phải **O** thì thêm một robot vào ô đó, mỗi robot có `id` và icon riêng.
- Mỗi ô chứa tối đa 1 robot; click lại vào robot đã đặt thì xóa robot đó, các robot còn lại được **đánh lại id liên tục** (xóa R2 thì R3 thành R2), nên robot đầu tiên luôn là R1.
- Khối Robot có dòng gợi ý: chỉ nhóm CSP và Adversarial dùng nhiều robot, các nhóm khác chỉ dùng R1.
- Phải có **ít nhất 1 robot** thì nút Run mới dùng được; khi chưa có robot, dải thông báo hiện gợi ý đặt robot.

### US1.5: Chỉnh thuộc tính robot
- Mỗi robot có một hàng trong danh sách Robot, hiện được **pin** (nhập số nguyên dương) và **năng lực** (bật/tắt: được vào ô H).
- Giá trị mới có hiệu lực cho lần Run kế tiếp.
- Mặc định khi vừa đặt robot: **pin 30**, **năng lực bật** (được vào ô H). Pin nhập là số nguyên từ 1 đến 99.

### US1.6: Đặt tác nhân hiểm họa *(chỉ dùng cho nhóm Adversarial)*
- Có chế độ đặt **1 tác nhân hiểm họa** lên một ô không phải **O**; đặt lần nữa thì chuyển vị trí; click vào đúng ô đang có tác nhân thì **xóa** nó.
- Khi chạy thuật toán không thuộc nhóm Adversarial, tác nhân này bị bỏ qua: frontend không gửi `hazard` lên backend (gửi `null`) và không vẽ tác nhân khi phát lại.
- Khi chạy thuật toán nhóm Adversarial mà chưa đặt tác nhân thì có thông báo yêu cầu đặt.

---

## M2. Chọn thuật toán (Algorithm Selection)

### US2.1: Danh sách thuật toán theo nhóm
- Danh sách được lấy từ backend (`GET /api/algorithms`), không viết cứng trên giao diện.
- Thuật toán hiển thị theo nhóm, đúng thứ tự: Uninformed, Informed, Local, Complex Environment, CSP, Adversarial.
- Nhóm chưa có thuật toán thì không hiện.

### US2.2: Chọn đúng 1 thuật toán
- Tại một thời điểm chỉ chọn được 1 thuật toán (dropdown).
- Thuật toán đang chọn được hiển thị rõ; có thuật toán mặc định khi mở trang.
- Đang chạy/phát lại thì không đổi được thuật toán.

---

## M3. Thực thi thuật toán (Run & Execution)

### US3.1: Chạy thuật toán
- Bấm **Run** thì gửi bản đồ, danh sách robot (vị trí, pin, năng lực), tác nhân hiểm họa (nếu có) và `id` thuật toán lên backend (`POST /api/run`).
- Trong lúc chờ backend trả kết quả, giao diện bị khóa (không chỉnh bản đồ, không bấm Run lần nữa) và dải thông báo hiện "Đang chạy thuật toán…".
- Chạy xong thì giao diện chuyển sang chế độ phát lại và bắt đầu animation tự động.
- `algorithm` không tồn tại thì backend trả `404` kèm `error`.

### US3.2: Nhận chuỗi bước
- Backend trả về `status`, `message`, `fog`, `steps`, và tùy chọn `output` (xem US3.4).
- Mỗi bước có `type` và `robot_id`. Ban đầu có 2 loại: `move` (đi sang 1 ô kề, 4 hướng) và `rescue` (cứu nạn nhân ở ô đang đứng).
- Robot không đi vào ô **O**; robot không có năng lực thì không đi vào ô **H**.
- Mỗi bước `move` kèm trường `battery`: pin còn lại của robot đó sau bước.
- Frontend bỏ qua loại bước nó chưa biết (để thêm loại bước mới sau này không làm hỏng cái cũ).
- Có lời giải thì `status = "solved"` và `message` có số nạn nhân đã cứu.

### US3.3: Không có lời giải
- Khi thuật toán không cứu được hết (ví dụ nạn nhân bị vật cản bao kín, robot hết pin) thì `status = "no_solution"`, `message` = "Không tìm được lời giải".
- `steps` chứa những gì robot đã làm trước khi dừng (có thể rỗng); frontend vẫn phát lại bình thường rồi hiển thị `message`.
- Lý do chi tiết hơn của từng trường hợp vô nghiệm để mở rộng sau.

### US3.4: Chi tiết thực thi (output panel)
- Ở chế độ phát lại, bảng **"Chi tiết thực thi"** hiện dưới dải thông báo; ở chế độ Setup thì ẩn.
- Response có `output` thì hiện **nguyên văn** `output`.
- Không có `output` thì tự sinh từ `steps`, **mỗi bước một dòng**, đánh số theo vị trí thật của bước trong `steps` (khớp bộ đếm "Bước hiện tại / Tổng"):
  - `move` → "Bước 3: R1 đi tới (0, 1), pin còn 19"
  - `rescue` → "Bước 4: R1 cứu nạn nhân tại (0, 1)"
  - `reveal` → "Bước 5: R1 nhìn thấy 3 ô"
  - `hazard_move` → "Bước 6: Hiểm họa đi tới (2, 3)"
  - Loại bước chưa biết thì bỏ qua.
- `steps` rỗng và không có `output` thì hiện "Robot không thực hiện bước nào."
- Nội dung chỉ đổi khi có kết quả mới, không reset thanh cuộn mỗi lần tự chạy, Next hay Previous.
- Bấm **Đặt lại** thì bảng ẩn.

---

## M4. Hiển thị robot & animation

### US4.1: Icon robot
- Mỗi robot có icon nằm trên ô đang đứng, phân biệt được các robot với nhau (nhãn id trên icon).
- Ở chế độ Setup, icon hiện tại vị trí xuất phát.

### US4.2: Di chuyển
- Bước `move` làm icon robot trượt sang ô kề (có animation), không "nhảy" tức thì.
- Thời gian animation của một bước co giãn theo thanh tốc độ.

### US4.3: Cứu nạn nhân
- Bước `rescue` làm ô **V** chuyển sang trạng thái **đã cứu** (hiển thị khác ô V chưa cứu, có hiệu ứng ngắn).
- Previous lùi bước `rescue` thì ô trở lại thành **V** chưa cứu.

### US4.4: Khu vực nguy hiểm
- Ô **H** nhìn khác ô **E** rõ ràng (ký hiệu, nền xám nhạt và sọc chéo).
- Chạy thuật toán có tính chi phí (ví dụ UCS, A*) thì đường đi của robot vòng tránh ô **H** khi có đường vòng rẻ hơn.

### US4.5: Sương mù *(chỉ nhóm Complex Environment)*
- Ô robot chưa nhìn thấy được phủ lớp sương mù; ô đã nhìn thấy thì hiện bình thường.
- Sương mù thay đổi đúng theo các bước phát lại (Next/Previous cũng đúng).
- Dữ liệu sương mù đi qua cờ `fog` và loại bước `reveal` (xem `data-contract.md`).

### US4.6: Tác nhân hiểm họa *(chỉ nhóm Adversarial)*
- Tác nhân có icon riêng, khác icon robot, di chuyển theo các bước phát lại (loại bước `hazard_move`).
- Next/Previous cũng đưa tác nhân về đúng vị trí tương ứng.

### US4.7: Pin còn lại của robot
- Ở chế độ phát lại, hàng của mỗi robot trong menu hiện **pin còn lại / pin ban đầu** (ví dụ `14 / 20`).
- Giá trị cập nhật theo từng bước; Next/Previous cũng đưa pin về đúng giá trị tương ứng.
- Ở chế độ Setup thì hàng robot hiện ô nhập pin như bình thường.

---

## M5. Điều khiển phát lại (Playback Control)

### US5.1: Chỉnh tốc độ
- Có thanh trượt tốc độ; kéo thì animation nhanh/chậm ngay cả khi đang chạy.
- Tốc độ thấp nhất đủ chậm để theo dõi từng bước, cao nhất đủ nhanh để xem tổng thể.

### US5.2: Pause / Resume
- Đang chạy tự động, bấm **Pause** thì dừng ở trạng thái hiện tại; bấm lại (**Resume**) thì chạy tiếp từ chỗ dừng.
- Chạy đến hết `steps` thì tự dừng và hiển thị `message` kết quả.

### US5.3: Next
- Chỉ dùng được khi đang Pause (hoặc đã chạy xong); bấm thì phát đúng **1 bước** kế tiếp.
- Ở bước cuối thì nút Next bị vô hiệu.

### US5.4: Previous
- Chỉ dùng được khi đang Pause (hoặc đã chạy xong); bấm thì lùi đúng **1 bước**: robot đi ngược về ô cũ (pin trở về giá trị trước bước), ô vừa cứu trở lại thành **V**.
- Ở trạng thái ban đầu thì nút Previous bị vô hiệu.
- Người dùng luôn thấy lùi từng bước, không bao giờ nhảy về trạng thái đầu.

### Nút Đặt lại
- Thoát chế độ phát lại, mở khóa Setup, giữ nguyên bản đồ đã dựng để người dùng sửa.

---

## M6. Nền tảng mở rộng thuật toán (Algorithm Extensibility)

### US6.1: Thêm thuật toán chỉ bằng logic Python
- Thêm một thuật toán = tạo **1 file** trong thư mục nhóm tương ứng, viết class theo khuôn chung (`id`, `name`, `group`, `run`).
- File thuật toán không chứa code về giao diện hay animation; chỉ gọi `recorder` để ghi bước.
- Thuật toán muốn hiện văn bản riêng ở bảng chi tiết thì gọi `recorder.set_output(text)`; không gọi thì frontend tự sinh từ `steps`.

### US6.2: Tự xuất hiện trong danh sách
- Thêm file mới, khởi động lại server thì thuật toán tự hiện trong dropdown đúng nhóm.
- Không phải sửa `routes.py`, `registry.py` hay file frontend.

### US6.3: Định dạng kết quả chung
- Mọi thuật toán ghi bước qua `recorder` và trả cùng một cấu trúc (`status`, `message`, `fog`, `steps`, và `output` nếu có).
- Mỗi bước có `robot_id` (trừ `hazard_move`).
- Frontend phát lại được kết quả mà không cần biết thuật toán bên trong.

### US6.4: Core CSP hỗ trợ đủ 4 thuật toán
- Phần dùng chung của CSP (biến, miền giá trị, ràng buộc) đủ cho cả Backtracking, Forward checking, Arc consistency, Min-conflicts.
- Bỏ bớt 1 thuật toán thì 3 thuật toán còn lại vẫn chạy bình thường, không phải sửa phần dùng chung.