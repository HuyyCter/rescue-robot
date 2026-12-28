# UI Overview: Giao diện ứng dụng Robot Tìm Kiếm Nạn Nhân

> Bản **nháp để duyệt**. Phần đánh dấu *(đề xuất)* là ý của AI, chưa chốt. **Layout và bảng màu giữ nguyên** như đồ án Hút Bụi; phần thêm mới chỉ để đáp ứng bài toán mới (nhiều robot, 4 loại ô, sương mù, tác nhân hiểm họa, pin).

---

## 1. Nguyên tắc giao diện

- **Bản đồ là trung tâm.** Chiếm phần lớn màn hình, là thứ người dùng nhìn nhiều nhất.
- **Mọi điều khiển nằm trong 1 khung menu duy nhất**: setup bản đồ, chọn thuật toán, Run, điều khiển phát lại.
- **Theme sáng**, chỉ **1 màu primary**, còn lại dùng màu **neutral** (xám).
- Giao diện đơn giản, không trang trí thừa.

---

## 2. Bố cục tổng thể

Một trang duy nhất, chia 2 vùng: **Menu** (trái) và **Khu vực bản đồ** (phải, chiếm phần lớn).

```
┌───────────────────────────────────────────────────────────────┐
│  🤖 Robot Tìm Kiếm Nạn Nhân                                    │  ← Header (chỉ tên app)
├────────────────┬──────────────────────────────────────────────┤
│  MENU          │                                              │
│                │          ┌────┬────┬────┬────┐               │
│ 1. Bản đồ      │          │ E  │ V  │ O  │ E  │               │
│  Hàng   [ 6 ]  │          ├────┼────┼────┼────┤               │
│  Cột    [ 6 ]  │          │ E  │ 🤖 │ H  │ V  │               │
│  [Tạo lưới]    │          │    │ R1 │    │    │               │
│                │          ├────┼────┼────┼────┤               │
│  Công cụ vẽ    │          │ H  │ E  │ 🤖 │ O  │               │
│  (E)(O)(H)(V)  │          │    │    │ R2 │    │               │
│  (🤖)(⚠)       │          ├────┼────┼────┼────┤               │
│                │          │ E  │ E  │ V  │ E  │               │
│  Robot         │          └────┴────┴────┴────┘               │
│  R1 Pin[20] ☑  │                                              │
│  R2 Pin[15] ☐  │   E Đất trống  O Vật cản  H Nguy hiểm  V Nạn nhân │
│                │  ┌─────────────────────────────────────────┐ │
│ 2. Thuật toán  │  │ Đã cứu 2 nạn nhân          Bước 12 / 30 │ │
│  [ BFS      ▾ ]│  └─────────────────────────────────────────┘ │
│                │  ┌─ Chi tiết thực thi ─────────────────────┐ │
│ 3. Chạy        │  │ Bước 11: R1 đi tới (2, 3), pin còn 14   │ │
│  [  ▶ Run   ]  │  │ Bước 12: R1 cứu nạn nhân tại (2, 3)     │ │
│  ⏮   ⏸   ⏭    │  └─────────────────────────────────────────┘ │
│  Tốc độ ──●─   │                                              │
│  [ Đặt lại ]   │                                              │
└────────────────┴──────────────────────────────────────────────┘
```

Menu dài hơn bản cũ nên **cuộn dọc** được khi không đủ chiều cao màn hình *(đề xuất)*.

---

## 3. Khung Menu (bên trái)

Vẫn 3 nhóm, xếp từ trên xuống theo thứ tự người dùng thao tác.

### 3.1. Nhóm "Bản đồ" *(đổi tên từ "Sàn nhà")*
- Ô nhập **số hàng** và **số cột** (tối đa **10×10**).
- Nút **Tạo lưới**: tạo bản đồ mới, mọi ô mặc định là **E**.
- **Công cụ vẽ**: chọn một công cụ rồi click vào ô trên bản đồ để áp dụng.

| Công cụ | Tác dụng khi click ô |
|---|---|
| **E / O / H / V** | Đổi ô sang loại tương ứng |
| **Robot** | Ô chưa có robot (và không phải O): thêm robot. Click vào robot đã đặt: xóa robot đó, các robot còn lại được đánh lại số (xóa R2 thì R3 thành R2) |
| **Hiểm họa** | Đặt tác nhân hiểm họa (chỉ có 1, đặt lần nữa thì chuyển vị trí, click vào ô đang có tác nhân thì xóa). Chỉ dùng cho nhóm Adversarial |

- **Danh sách Robot** (hiện khi đã đặt robot): mỗi robot một hàng gồm nhãn `R1`, `R2`..., ô nhập **Pin**, và công tắc **năng lực** (☑ = được vào ô H). Sửa trực tiếp trên hàng, không cần chọn robot trên bản đồ *(đề xuất)*.
  - Khi đang chạy/phát lại, ô Pin chuyển thành chỉ đọc và hiện **pin còn lại / pin ban đầu** (ví dụ `14 / 20`), cập nhật theo từng bước (Next/Previous cũng đúng).
  - Mặc định khi đặt robot: **pin 30** (nhập từ 1 đến 99), **năng lực bật**.
  - Dưới tiêu đề "Robot" có 1 dòng gợi ý nhỏ: *Chỉ nhóm CSP và Adversarial dùng nhiều robot, các nhóm khác chỉ dùng R1.*

### 3.2. Nhóm "Thuật toán"
- Một dropdown **chọn đúng 1 thuật toán**.
- Chia thành **6 nhóm**: Uninformed, Informed, Local, Complex Environment, CSP, Adversarial.
- Danh sách lấy tự động từ backend, không viết cứng trên giao diện.

### 3.3. Nhóm "Chạy"
- Nút **Run**.
- Nút **Previous / Pause (Resume) / Next**. Previous và Next chỉ bấm được khi đang Pause hoặc đã chạy xong.
- Thanh trượt **Tốc độ**.
- Nút **Đặt lại**: thoát chế độ chạy, quay về Setup để sửa bản đồ (giữ nguyên bản đồ đã dựng).

---

## 4. Khu vực bản đồ (bên phải)

- Bản đồ gồm các **ô vuông**, **căn giữa** vùng hiển thị, kích thước ô tự co giãn cho vừa vùng.
- Mỗi ô **hiển thị rõ ký hiệu** ở giữa ô.
- **Robot** là icon nằm trên ô đang đứng, kèm nhãn `R1`, `R2`... để phân biệt. Ký hiệu ô bên dưới thu nhỏ lại ở góc ô để vẫn biết robot đang đứng trên ô loại gì (ví dụ robot đang ở trong vùng H) *(đề xuất)*.
- **Tác nhân hiểm họa** có icon riêng, khác hình robot.
- Bên dưới bản đồ có 2 dải:
  - **Chú thích**: E, O, H, V (và sương mù khi đang dùng).
  - **Dải thông báo**: hiện thông báo kiểm tra nhập liệu (vượt giới hạn, chưa có robot, chưa đặt hiểm họa...), `message` kết quả khi chạy xong, bộ đếm **Bước hiện tại / Tổng số bước** khi phát lại, và dòng "Đang chạy thuật toán…" trong lúc chờ backend.

### 4.1. Bảng "Chi tiết thực thi" (output panel)

Giữ từ đồ án Hút Bụi.
- Nằm **dưới dải thông báo**, cao cố định (khoảng 200px), cuộn dọc khi nội dung dài. Tiêu đề "Chi tiết thực thi", nội dung chữ monospace. Dùng màu `surface`, `border`, bo góc như khung menu, không thêm màu mới.
- Chỉ hiện ở chế độ **đang chạy / phát lại**; ẩn ở Setup và sau khi bấm Đặt lại. Khi bảng hiện, bản đồ tự co lại cho vừa vùng.
- **Nội dung:** nếu response có `output` thì hiện nguyên văn; nếu không thì tự sinh từ `steps`, mỗi bước một dòng:

| Loại bước | Dòng hiển thị |
|---|---|
| `move` | `Bước 3: R1 đi tới (0, 1), pin còn 19` |
| `rescue` | `Bước 4: R1 cứu nạn nhân tại (0, 1)` |
| `reveal` | `Bước 5: R1 nhìn thấy 3 ô` |
| `hazard_move` | `Bước 6: Hiểm họa đi tới (2, 3)` |

- Số thứ tự là vị trí thật của bước trong `steps`, **khớp bộ đếm** "Bước hiện tại / Tổng" ở dải thông báo. Loại bước chưa biết thì bỏ qua. `steps` rỗng và không có `output` thì hiện "Robot không thực hiện bước nào."
- Nội dung chỉ đổi khi có kết quả mới, **không đổi theo Next/Previous** (để không reset thanh cuộn).

### 4.2. Cách phân biệt các loại ô (chỉ dùng primary + neutral)

| Ô | Nền | Chữ / ký hiệu |
|---|---|---|
| **E** (Empty) | Trắng | Chữ neutral nhạt |
| **O** (Obstacle) | Neutral đậm | Chữ trắng |
| **H** (Hazard) | Neutral nhạt, **sọc chéo** | Chữ neutral đậm |
| **V** (Victim) chưa cứu | **Primary nhạt**, viền primary | Chữ primary đậm |
| **V** đã cứu | Trắng, viền primary | Dấu **✓** primary |
| **Sương mù** *(nhóm Complex Environment)* | Neutral trung bình | Dấu **?** trắng (ẩn loại ô thật) |
| **Robot** | Icon primary đậm + nhãn `Rn` | — |
| **Tác nhân hiểm họa** | Icon neutral rất đậm | — |

Vì chỉ có 1 màu nên các loại ô phân biệt bằng **độ đậm nhạt, họa tiết (sọc) và ký hiệu**, không dựa vào nhiều màu. Ô H dùng sọc chéo (CSS thuần, không ảnh hưởng theme) để khác rõ với ô E và ô O.

---

## 5. Hai trạng thái của giao diện

| Trạng thái | Bản đồ | Menu |
|---|---|---|
| **Setup** | Click ô để chỉnh được (theo công cụ đang chọn) | Mọi điều khiển setup dùng được; Previous/Pause/Next bị khóa; **Run chỉ dùng được khi có ít nhất 1 robot** |
| **Đang chạy / phát lại** | **Khóa**, không chỉnh ô, không đặt/xóa robot | Phần Bản đồ (danh sách Robot chỉ còn hiển thị pin còn lại) và chọn thuật toán bị khóa; điều khiển phát lại dùng được |

Lý do khóa: tránh sửa bản đồ giữa chừng làm kết quả đang phát lại không còn khớp. Muốn sửa lại thì bấm **Đặt lại**. Bảng "Chi tiết thực thi" **ẩn ở Setup** và **hiện ở Đang chạy / phát lại**.

---

## 6. Theme

### 6.1. Màu *(giữ nguyên bảng cũ, thêm 2 mức neutral)*

| Vai trò | Giá trị |
|---|---|
| **Primary** | Xanh dương `#2563EB` |
| Primary nhạt (nền ô V, hover) | `#DBEAFE` |
| Nền trang | Neutral 50 `#FAFAFA` |
| Nền khung menu / ô E | Trắng `#FFFFFF` |
| Viền | Neutral 200 `#E5E5E5` |
| Chữ chính | Neutral 900 `#171717` |
| Chữ phụ | Neutral 500 `#737373` |
| Ô Obstacle | Neutral 800 `#262626` |
| **Mới:** nền ô Hazard (nền sọc) | Neutral 300 `#D4D4D4` |
| **Mới:** nền ô sương mù | Neutral 400 `#A3A3A3` |

Tất cả màu khai báo thành **biến CSS** ở một chỗ (`theme.css`), muốn đổi màu primary chỉ sửa 1 dòng.

### 6.2. Khác
- Font: font hệ thống mặc định (không tải font ngoài).
- Bo góc nhẹ cho nút, ô nhập, khung menu.
- Nút **Run** là nút duy nhất dùng nền primary đặc, để nổi bật hành động chính. Các nút còn lại dùng kiểu viền / nền neutral.

---

## 7. Các điểm đã chốt

1. Có **dải thông báo và chú thích** dưới bản đồ (lỗi nhập liệu, `message` kết quả, bộ đếm bước).
2. Hiển thị **pin còn lại** của từng robot ở hàng trong danh sách Robot khi phát lại; backend trả pin sau mỗi bước (xem `data-contract.md`).
3. Ô **H** dùng nền neutral nhạt với sọc chéo.
4. Layout và bảng màu giữ nguyên như đồ án Hút Bụi.
5. Giữ **bảng "Chi tiết thực thi"** từ đồ án Hút Bụi, đặt dưới dải thông báo (mục 4.1).
6. Giới hạn: bản đồ tối đa **10×10**, tối đa **5 nạn nhân**; pin mặc định 30 (nhập 1 đến 99), năng lực mặc định bật.
7. Hiểm họa xóa bằng cách click vào ô đang có tác nhân; xóa robot thì id đánh lại liên tục; khối Robot có dòng gợi ý về nhiều robot.