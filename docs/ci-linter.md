# Hướng dẫn CI, Pre-commit & Linter – Robot Tìm Kiếm Nạn Nhân

Tài liệu này mô tả hệ thống **CI (GitHub Actions)**, **Pre-commit hooks**, **Linter / Formatter (Ruff)** và **bộ kiểm thử tự động (pytest)** được thiết lập cho dự án, cùng các lệnh chạy nhanh ở máy cá nhân trước khi commit/push hoặc tạo Pull Request.

---

## 1. Tổng quan Workflow CI

File cấu hình: `.github/workflows/ci.yml`

CI tự động chạy mỗi khi:
- Có `push` lên nhánh `main` hoặc các nhánh `ci/**`
- Có `pull_request` nhắm vào nhánh `main`

Workflow gồm **3 job chạy song song**:

| Job | Nội dung kiểm tra |
|---|---|
| `linter` | `uv lock --check` → `uv sync --frozen` → `pre-commit validate-config` → `ruff check .` → `ruff format --check .` |
| `test` | `uv sync --frozen` → `pytest -v` (unit test + API smoke test + contract test) |
| `frontend` | Kiểm tra cú pháp ES Modules cho toàn bộ `frontend/js/*.js` bằng `node --check` (Node 22) |

> **Lưu ý về frontend:** Hiện tại CI **chỉ kiểm tra cú pháp JS**, chưa bật kiểm tra tồn tại file static trong `frontend/index.html` vì `frontend/css/output.css` chưa được tạo. Sau khi bổ sung `output.css`, có thể mở rộng thêm smoke test kiểm tra các file `/css/*` và `/js/*` trả về HTTP `200`.

---

## 2. Pre-commit Hooks

File cấu hình: `.pre-commit-config.yaml`

Pre-commit giúp tự động kiểm tra và format code **ngay trước mỗi lần `git commit`**, tránh đẩy lỗi lint/format lên GitHub.

### Các hook đang bật

| Hook | Tác dụng |
|---|---|
| `check-yaml` | Kiểm tra cú pháp các file `.yml` / `.yaml` (như workflow CI) |
| `check-merge-conflict` | Chặn commit nếu còn sót dấu conflict (`<<<<<<<`, `=======`, `>>>>>>>`) |
| `check-added-large-files` | Chặn commit nhầm file dung lượng lớn |
| `ruff-check` | Chạy `uv run ruff check --fix` cho các file Python (dùng đúng phiên bản trong `uv.lock`) |
| `ruff-format` | Chạy `uv run ruff format` cho các file Python |
| `js-syntax-check` | Chạy `node --check` cho các file trong `frontend/js/*.js` |

### Cài đặt và sử dụng ở máy cá nhân

```bash
# 1. Cài dependencies (bao gồm pre-commit, ruff, pytest)
uv sync

# 2. Kích hoạt git hook (chỉ cần chạy 1 lần sau khi clone repo)
uv run pre-commit install

# 3. (Tùy chọn) Chạy thử toàn bộ hook trên toàn bộ repo
uv run pre-commit run --all-files
```

---

## 3. Linter & Formatter (Ruff)

Cấu hình nằm trong `pyproject.toml` dưới mục `[tool.ruff]` và `[tool.ruff.lint]`:

- **Python mục tiêu:** `py313`
- **Độ dài dòng format:** `88` ký tự
- **Nhóm rule đang bật:**
  - `E`, `W`: lỗi style chuẩn PEP 8 (pycodestyle) — bỏ qua `E501` để không bắt lỗi độ dài dòng trên comment/docstring tiếng Việt
  - `F`: lỗi logic cơ bản như biến chưa dùng, import thừa, tên chưa định nghĩa (Pyflakes)
  - `I`: tự động sắp xếp thứ tự `import` (isort)
  - `B`: cảnh báo lỗi tiềm ẩn hay gặp (flake8-bugbear)
  - `UP`: dùng cú pháp Python hiện đại (pyupgrade)
  - `SIM`: đơn giản hóa biểu thức (flake8-simplify)

### Lệnh dùng hằng ngày

```bash
# Kiểm tra lỗi lint
uv run ruff check .

# Tự động sửa các lỗi lint có thể sửa (như sắp xếp import, xóa import thừa)
uv run ruff check --fix .

# Kiểm tra format (không sửa file)
uv run ruff format --check .

# Tự động format toàn bộ code Python
uv run ruff format .
```

---

## 4. Bộ test tự động (`pytest` + `pytest-timeout`)

Cấu hình nằm trong `pyproject.toml` dưới mục `[tool.pytest.ini_options]`:
- `pythonpath = ["."]` để import trực tiếp `backend.*`
- `testpaths = ["tests"]`
- `timeout = 5` (giây/test) để phát hiện sớm vòng lặp vô hạn hoặc thuật toán bị treo (đặc biệt với IDS, RBFS, AND-OR, Local Beam, Belief)

### Cấu trúc thư mục `tests/`

| File | Vai trò |
|---|---|
| `tests/test_core.py` | Unit test cho tầng nền: `Grid`, `Recorder`, `Problem`, `Node`, `child_node`, `record_path`, `PriorityFrontier`. |
| `tests/test_api_and_contracts.py` | Smoke test Flask (`GET /`, `GET /api/algorithms`, `POST /api/run` trả `404` khi sai tên thuật toán), kiểm tra tính hợp lệ của `registry`, và **Contract Test tự động** chạy trên mọi thuật toán đã cài đặt. |

### Contract Test hoạt động ra sao?

Khi một thành viên thêm file thuật toán mới vào `backend/algorithms/<nhóm>/`, `registry` tự nhận diện thuật toán đó và `tests/test_api_and_contracts.py` sẽ **tự động kiểm tra** theo đúng hợp đồng dữ liệu (`docs/data-contract.md`):
- Trả về HTTP `200` với đủ các trường `status`, `message`, `fog`, `steps`.
- Mỗi bước `move` chỉ đi sang **1 ô kề** (4 hướng), không đi vào ô `O`, không đi vào ô `H` khi `can_enter_hazard = False`.
- Pin sau mỗi bước giảm đúng `grid.cost(to)` và không âm.
- Nếu `status == "solved"`, mọi nạn nhân trên bản đồ đều đã có bước `rescue` hợp lệ.
- Không crash ở trường hợp biên (0 nạn nhân, nạn nhân bị tường bao kín vô nghiệm).

*(Khi chưa có thuật toán nào được cài đặt, 2 bài contract test sẽ tự động `SKIP` thay vì báo lỗi.)*

---

## 5. Checklist chạy tại máy trước khi push / mở PR

**Trên Windows PowerShell:**
```powershell
uv lock --check
uv run pre-commit validate-config
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
Get-ChildItem frontend/js/*.js | ForEach-Object { node --check $_.FullName }
```

**Trên macOS / Linux (Bash):**
```bash
uv lock --check
uv run pre-commit validate-config
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
for f in frontend/js/*.js; do node --check "$f"; done
```

---

## 6. Xử lý các lỗi CI thường gặp

| Lỗi trên CI | Nguyên nhân & Cách sửa |
|---|---|
| `uv lock --check` thất bại | Đã sửa `pyproject.toml` nhưng chưa cập nhật `uv.lock`. Chạy `uv lock` rồi commit cả `uv.lock`. |
| `pre-commit validate-config` thất bại | Sai cú pháp YAML hoặc khai báo hook trong `.pre-commit-config.yaml`. |
| `ruff check .` báo lỗi | Chạy `uv run ruff check --fix .` để tự sửa; các lỗi còn lại sửa theo gợi ý dòng/cột của Ruff. |
| `ruff format --check .` báo lỗi | Chạy `uv run ruff format .` rồi commit lại. |
| `pytest` báo `Timeout (>5.0s)` | Thuật toán có vòng lặp vô hạn hoặc duyệt quá sâu trên bản đồ nhỏ trong test. Kiểm tra lại điều kiện dừng / `explored` / vòng lặp nhánh. |
| `node --check` báo `SyntaxError` | Sai cú pháp JavaScript ở file được in ra trong log. |
