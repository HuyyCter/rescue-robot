# Cấu trúc thư mục: Robot Tìm Kiếm Nạn Nhân

> Cấu trúc kế thừa từ đồ án Hút Bụi, chỉ sửa/thêm những chỗ bài toán mới bắt buộc. Các file ở mức "chi tiết bên trong" (nội dung từng hàm, đặc tả từng nhóm thuật toán) có file riêng.

---

## 1. Nguyên tắc chia cấu trúc

Giữ nguyên 6 nguyên tắc của bản Hút Bụi:

1. **Backend và Frontend ở 2 thư mục riêng**, giao tiếp duy nhất qua HTTP (JSON).
2. **Backend chia 3 tầng, phụ thuộc một chiều**: `api` → `algorithms` → `core`. Tầng dưới không biết tầng trên tồn tại.
3. **Mỗi thuật toán = 1 file** trong thư mục nhóm tương ứng. Thêm thuật toán mới không phải sửa file nào khác.
4. **Thuật toán không biết gì về animation.** Nó chỉ "ghi lại" những gì robot làm qua `recorder`. Frontend phát lại những gì đã ghi.
5. **Frontend không framework, không build tool.** HTML + CSS + JS thuần (ES modules), chia file theo trách nhiệm.
6. **Mở rộng bằng cách thêm, không sửa cái cũ.** Khái niệm riêng của từng nhóm (belief state, mô hình CSP, trạng thái trò chơi đối kháng...) được thêm bằng **file mới trong thư mục nhóm cần nó**, không nhồi vào `grid.py`. Không ép mọi thuật toán theo một mô hình bài toán cứng, mỗi thuật toán tự quyết cách dùng `grid`, `robots` và `recorder`.

---

## 2. Cây thư mục

```
victim-search-robot/
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
├── README.md
├── run.py
│
├── docs/
│   ├── project-overview.md
│   ├── feat-overview.md
│   ├── ui-overview.md
│   ├── data-contract.md
│   ├── project-structure.md
│   ├── pseudo-code.md
│   ├── algo-search-model.md
│   ├── algo-uninformed.md
│   ├── algo-informed.md
│   └── algo-local.md
│
├── backend/
│   ├── __init__.py
│   ├── app.py
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── grid.py
│   │   ├── robot.py
│   │   └── recorder.py
│   │
│   └── algorithms/
│       ├── __init__.py
│       ├── base.py
│       ├── registry.py
│       ├── node.py
│       ├── problem.py
│       ├── uninformed/
│       │   ├── __init__.py
│       │   ├── bfs.py
│       │   ├── ucs.py
│       │   └── ids.py
│       ├── informed/
│       │   ├── __init__.py
│       │   ├── greedy_best_first.py
│       │   ├── a_star.py
│       │   └── rbfs.py
│       ├── local/
│       │   ├── __init__.py
│       │   ├── tour.py                  # file phụ, nội dung chốt khi viết đặc tả
│       │   ├── hill_climbing.py
│       │   ├── local_beam.py
│       │   └── simulated_annealing.py
│       ├── complex_env/
│       │   ├── __init__.py
│       │   ├── belief.py                # file phụ, nội dung chốt khi viết đặc tả
│       │   ├── and_or.py
│       │   ├── no_observation.py
│       │   └── partially_observable.py
│       ├── csp/
│       │   ├── __init__.py
│       │   ├── csp_model.py             # file phụ, nội dung chốt khi viết đặc tả
│       │   ├── backtracking.py
│       │   ├── forward_checking.py
│       │   ├── arc_consistency.py
│       │   └── min_conflicts.py
│       └── adversarial/
│           ├── __init__.py
│           ├── game.py                  # file phụ, nội dung chốt khi viết đặc tả
│           ├── minimax.py
│           ├── alpha_beta.py
│           └── expectimax.py
│
└── frontend/
    ├── index.html
    ├── css/
    │   ├── theme.css
    │   ├── base.css
    │   ├── layout.css
    │   ├── menu.css
    │   ├── grid.css
    │   └── output.css
    └── js/
        ├── main.js
        ├── api.js
        ├── store.js
        ├── menu.js
        ├── robot-panel.js
        ├── grid-view.js
        ├── notice.js
        ├── output-view.js
        └── player.js
```

Các file thuật toán trong cây là **dự kiến** (đúng 18 thuật toán đã chốt, CSP có 4 vì chưa chọn xong 3). Tạo dần khi viết từng nhóm, không tạo hết một lượt. Các file phụ (`tour.py`, `belief.py`, `csp_model.py`, `game.py`) đã có chỗ trong cây, nhưng **nội dung và phạm vi chỉ chốt khi viết đặc tả nhóm đó**.

---

## 3. Giải thích từng thành phần

### 3.1. Thư mục gốc

| File | Vai trò |
|---|---|
| `pyproject.toml` | Khai báo project và thư viện cho `uv`. Thư viện ban đầu chỉ có **Flask** (`uv add flask`). |
| `uv.lock` | `uv` tự sinh, khóa phiên bản. Không sửa tay. |
| `.python-version` | Phiên bản Python của project. |
| `.gitignore` | Bỏ qua `.venv/`, `__pycache__/`... |
| `README.md` | Cách cài và chạy (`uv sync`, `uv run run.py`). Ngắn gọn. |
| `run.py` | **Điểm khởi động.** Chỉ gọi `create_app()` và chạy server. Không chứa logic. |

### 3.2. `docs/`
Chứa toàn bộ tài liệu: 5 file nền (overview, feature, UI, data contract, structure), `pseudo-code.md` (mã giả của cô, nguồn để code bám theo), và các **file đặc tả thuật toán** `algo-*.md` (viết dần theo từng nhóm: hiện có `algo-search-model.md` cho mô hình dùng chung của Uninformed + Informed, `algo-uninformed.md`, `algo-informed.md`, `algo-local.md`). Là nơi tập trung context để đưa cho AI ở các phiên làm việc khác.

---

### 3.3. `backend/`: nơi viết thuật toán

#### `backend/app.py`
Giữ nguyên: `create_app()` tạo Flask, đăng ký routes, phục vụ luôn thư mục `frontend/`. Không chứa logic thuật toán.

#### `backend/api/`: tầng giao tiếp với frontend
| File | Vai trò |
|---|---|
| `routes.py` | 2 endpoint: `GET /api/algorithms` và `POST /api/run`. Nhận request, dựng `Grid` và danh sách `Robot`, tạo `recorder`, gọi thuật toán, đóng gói `status` / `message` / `fog` / `output` (nếu có) / `steps` thành JSON. **Không có logic thuật toán ở đây.** |

#### `backend/core/`: nền tảng dùng chung, không phụ thuộc ai
| File | Vai trò |
|---|---|
| `grid.py` | Mô hình bản đồ: hằng số ô (`E`, `O`, `H`, `V`), lớp `Grid` (kích thước, đọc/ghi ô, **chi phí ô**, các ô lân cận đi được theo năng lực robot, liệt kê/đếm nạn nhân...). **Sửa một lần ở đầu project** cho 4 loại ô mới, sau đó giữ ổn định. |
| `robot.py` *(mới)* | Lớp `Robot` nhỏ: `id`, `start`, `battery`, `can_enter_hazard`. `routes.py` dựng từ request, thuật toán đọc từ đây. |
| `recorder.py` | **Chìa khóa tách thuật toán khỏi animation.** Lệnh `move(robot_id, pos, battery)`, `rescue(robot_id, pos)`, và các lệnh mở rộng `reveal(...)`, `hazard_move(...)`. Giữ thêm cờ `fog` (`set_fog()`) và văn bản `output` (`set_output(text)`) để `routes.py` đưa vào response. |

#### `backend/algorithms/`: nơi sống của các thuật toán
| File / Thư mục | Vai trò |
|---|---|
| `base.py` | **Khuôn chung**: `id`, `name`, `group` và `run(self, grid, robots, hazard, recorder) -> bool`. *(đổi chữ ký so với bản Hút Bụi)* |
| `registry.py` | **Sổ đăng ký.** Tự quét các thư mục nhóm, gom mọi thuật toán. **Giữ nguyên** như bản Hút Bụi. File phụ (không chứa class `Algorithm`) trong thư mục nhóm được bỏ qua nên không ảnh hưởng. |
| `node.py` | Dùng cho các thuật toán duyệt cây/đồ thị (Uninformed, Informed). Gồm: `Node` (giữ nguyên), `child_node(problem, node, action)` *(mới)*, `record_path(goal_node, robot_id, recorder)` *(sửa: ghi theo `robot_id`, lấy pin từ state)*, `PriorityFrontier` *(mới: hàng đợi ưu tiên cho UCS, Greedy, A*)*. Chi tiết ở `algo-search-model.md`. |
| `problem.py` | **Lớp `Problem(grid, robot)`** *(viết lại)*: mô hình "1 robot đi cứu hết nạn nhân" dùng chung cho Uninformed và Informed. State là `(vị trí, nạn nhân còn lại, pin)`; có `initial_state`, `is_goal`, `actions`, `result`, `step_cost`, `heuristic`. Chi tiết ở `algo-search-model.md`. |
| `uninformed/` | BFS, UCS, IDS. |
| `informed/` | Greedy Best-First, A*, RBFS. |
| `local/` | Hill-climbing, Local beam, Simulated annealing. File phụ `tour.py` (thứ tự ghé nạn nhân). |
| `complex_env/` | AND-OR, No observation, Partially observable. File phụ `belief.py` (belief state). |
| `csp/` | Backtracking, Forward checking, Arc consistency, Min-conflicts. File phụ `csp_model.py` (biến, miền giá trị, ràng buộc dùng chung cho cả 4 thuật toán). |
| `adversarial/` | Minimax, Alpha-Beta, Expectimax. File phụ `game.py` (trạng thái trò chơi robot - hiểm họa). |

Tên thư mục nhóm khớp 1-1 với 6 nhóm của đề, và chính là nhóm hiện trong dropdown. File phụ nằm trong thư mục nhóm cần nó (đúng nguyên tắc số 6), nên bỏ bớt 1 thuật toán CSP thì `csp_model.py` vẫn còn nguyên cho 3 thuật toán còn lại. `node.py` và `problem.py` chỉ phục vụ Uninformed + Informed; các nhóm khác không bắt buộc dùng.

---

### 3.4. `frontend/`: giao diện và animation

Flask phục vụ thư mục này trực tiếp, không cần build.

#### `frontend/index.html`
Một trang duy nhất: header, khung menu bên trái, vùng bản đồ bên phải (kèm **chú thích** ô ở dạng HTML tĩnh, vị trí dải thông báo và bảng chi tiết thực thi). Chỉ chứa khung, nội dung do JS tạo.

#### `frontend/css/`: chia theo trách nhiệm
| File | Vai trò |
|---|---|
| `theme.css` | **Chỉ chứa biến CSS** (primary, các mức neutral gồm 2 mức mới, bo góc...). |
| `base.css` | Reset, font, kiểu nút / ô nhập / dropdown dùng chung. |
| `layout.css` | Bố cục 2 vùng (menu + bản đồ), căn giữa bản đồ, menu cuộn dọc. |
| `menu.css` | Giao diện khung menu, 3 nhóm điều khiển, danh sách Robot. |
| `grid.css` | Giao diện ô E/O/H/V (sọc chéo cho H), ô đã cứu, sương mù, icon robot, icon hiểm họa, dải thông báo, hiệu ứng cứu. |
| `output.css` | Giao diện bảng "Chi tiết thực thi" (khung, tiêu đề, vùng chữ monospace cuộn được). Giữ nguyên từ đồ án Hút Bụi. |

#### `frontend/js/`: chia theo trách nhiệm
| File | Vai trò |
|---|---|
| `main.js` | **Điểm vào.** Khởi tạo các module và nối chúng lại với nhau. |
| `api.js` | **Nơi duy nhất gọi backend** (`fetch`). |
| `store.js` | Trạng thái chung: kích thước, bản đồ, **danh sách robot**, **vị trí hiểm họa**, công cụ vẽ đang chọn, thuật toán đang chọn, chế độ (Setup / Đang chạy). |
| `menu.js` | Khung menu: hàng/cột, Tạo lưới, công cụ vẽ, dropdown thuật toán, các nút Run / Pause / Next / Previous / Đặt lại, thanh tốc độ. |
| `robot-panel.js` *(mới)* | Danh sách Robot trong menu: mỗi robot một hàng (nhãn, ô nhập pin, công tắc năng lực). Khi phát lại thì hiện **pin còn lại / pin ban đầu**. Tách riêng để `menu.js` không phình to. |
| `grid-view.js` | **Vẽ bản đồ**, các robot, tác nhân hiểm họa, sương mù; xử lý click theo công cụ vẽ ở chế độ Setup. Chỉ "vẽ", không biết thuật toán là gì. |
| `notice.js` *(mới)* | **Dải thông báo** dưới bản đồ: lỗi nhập liệu, `message` kết quả, bộ đếm `Bước hiện tại / Tổng`. |
| `output-view.js` | **Bảng "Chi tiết thực thi"**: hiện `output` của response, hoặc tự sinh văn bản từ `steps` (mỗi bước một dòng, có `robot_id` và pin). Ẩn khi ở Setup. Giữ từ đồ án Hút Bụi, sửa phần tự sinh văn bản cho nhiều robot và loại bước mới. |
| `player.js` | **Phát lại chuỗi bước**: giữ con trỏ `index`, tự chạy theo tốc độ, Pause, Next, Previous. **Tính trạng thái tại một `index`** bằng cách áp dụng các bước từ đầu (vị trí và pin từng robot, nạn nhân đã cứu, ô đã lộ, vị trí hiểm họa), rồi gọi `grid-view.js`, `robot-panel.js`, `notice.js` cập nhật. Bỏ qua loại bước chưa biết. |

---

## 4. Luồng dữ liệu tổng thể

```
[menu.js] bấm Run
    └─► [api.js] POST /api/run (bản đồ, robots, hazard, tên thuật toán)
            └─► [routes.py] dựng Grid + Robot ─► [registry.py] tìm thuật toán
                                   └─► thuật toán chạy, ghi bước qua [recorder.py]
            ◄── trả về status, message, fog, steps (JSON)
    └─► [player.js] phát lại từng bước
            ├─► [grid-view.js]   vẽ bản đồ, robot, hiểm họa, sương mù
            ├─► [robot-panel.js] cập nhật pin
            ├─► [notice.js]      cập nhật bước hiện tại, message kết quả
            └─► [output-view.js] hiện output của backend, hoặc văn bản tự sinh từ steps
```

---

## 5. Thêm một thuật toán mới thì làm gì?

Không đổi so với bản Hút Bụi:

1. Tạo **1 file** trong thư mục nhóm, ví dụ `backend/algorithms/informed/a_star.py`.
2. Viết class theo khuôn `base.py`, dùng `grid`, `robots` để đọc dữ liệu và `recorder` để ghi hành động.
3. Xong. Không sửa `routes.py`, không sửa frontend. Thuật toán tự xuất hiện trong dropdown.

---

## 6. Khác biệt so với đồ án Hút Bụi

| File | Thay đổi |
|---|---|
| `core/grid.py` | **Sửa** (4 loại ô, chi phí ô, năng lực robot) |
| `core/recorder.py` | **Sửa** (`robot_id`, `battery`, `rescue`, cờ `fog`, `output`, lệnh mở rộng) |
| `core/robot.py` | **Mới** |
| `algorithms/base.py` | **Sửa** chữ ký `run` |
| `algorithms/node.py` | **Sửa**: thêm `child_node`, `PriorityFrontier`; sửa `record_path` |
| `algorithms/problem.py` | **Viết lại** thành lớp `Problem` cho bài toán cứu nạn nhân |
| `algorithms/registry.py` | Giữ nguyên |
| `api/routes.py` | **Sửa** (dựng robots, đọc `hazard`, thêm `fog`, `output`) |
| `frontend/js/robot-panel.js`, `notice.js` | **Mới** |
| `frontend/js/output-view.js`, `frontend/css/output.css` | Giữ từ đồ án Hút Bụi, sửa văn bản tự sinh cho nhiều robot và loại bước mới |
| `frontend/js/menu.js`, `grid-view.js`, `player.js`, `store.js` | **Sửa** (nhiều robot, loại ô mới, loại bước mới) |
| `frontend/css/*` | **Sửa** `theme.css`, `grid.css`, `menu.css`; còn lại giữ |
| `app.py`, `run.py`, `api.js`, `main.js` | Giữ nguyên hoặc gần như nguyên |

---

## 7. Các điểm đã chốt

1. **Flask phục vụ luôn thư mục `frontend/`**, chạy 1 server (`uv run run.py`).
2. **Registry tự quét thư mục** để tìm thuật toán, không khai báo tay.
3. **Chưa có thư mục `tests/`**, thêm sau nếu cần.
4. **`grid.py` dùng chung cho mọi nhóm**, chỉ biết 4 loại ô E/O/H/V. Các "trạng thái" riêng của từng nhóm thuộc về nhóm đó và nằm trong file mới (nguyên tắc số 6).
5. **Tách file frontend theo trách nhiệm**: `robot-panel.js` và `notice.js` riêng, không dồn vào `menu.js` và `grid-view.js`.
6. **Cây thư mục liệt kê sẵn đủ file của 18 thuật toán** (CSP có 4), tạo dần khi viết từng nhóm.
7. **File phụ của từng nhóm** (`tour.py`, `belief.py`, `csp_model.py`, `game.py`) ghi sẵn trong cây, nội dung chốt khi viết đặc tả nhóm đó.
8. **`problem.py` là lớp `Problem`, `node.py` có `child_node` và `PriorityFrontier`**, dùng chung cho Uninformed + Informed.
9. **Giữ bảng "Chi tiết thực thi"** (`output-view.js`, `output.css`) từ đồ án Hút Bụi; thuật toán có thể gắn văn bản riêng qua `recorder.set_output(text)`.