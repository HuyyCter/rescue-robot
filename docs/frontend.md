File này chứa nội dung code của các file trong folder frontend

- index.html:
```
<!DOCTYPE html>
<html lang="vi">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Robot Tìm Kiếm Nạn Nhân</title>
    <link rel="stylesheet" href="/css/theme.css">
    <link rel="stylesheet" href="/css/base.css">
    <link rel="stylesheet" href="/css/layout.css">
    <link rel="stylesheet" href="/css/menu.css">
    <link rel="stylesheet" href="/css/grid.css">
    <link rel="stylesheet" href="/css/output.css">
</head>

<body>
    <header class="header">🤖 Robot Tìm Kiếm Nạn Nhân</header>

    <div class="app">
        <aside class="menu">
            <!-- 1. Bản đồ -->
            <section class="menu-group">
                <h2>1. Bản đồ</h2>
                <!-- Giới hạn tối đa (max) chốt khi làm, sẽ gán ở menu.js -->
                <div class="field-row">
                    <label>Hàng <input type="number" id="rows-input" min="1" value="6"></label>
                    <label>Cột <input type="number" id="cols-input" min="1" value="6"></label>
                </div>
                <button id="create-btn" class="full">Tạo lưới</button>
                <div class="hint">Chọn công cụ, rồi click vào ô trên bản đồ</div>
                <div class="brush-group">
                    <button class="brush" data-brush="E" title="Empty: đất trống">E</button>
                    <button class="brush" data-brush="O" title="Obstacle: vật cản">O</button>
                    <button class="brush" data-brush="H" title="Hazard: khu vực nguy hiểm">H</button>
                    <button class="brush" data-brush="V" title="Victim: nạn nhân">V</button>
                    <button class="brush" data-brush="R" title="Đặt robot (click vào robot đã đặt để xóa)">🤖</button>
                    <button class="brush" data-brush="A"
                        title="Tác nhân hiểm họa (chỉ dùng cho nhóm Adversarial)">⚠</button>
                </div>

                <!-- Danh sách robot: robot-panel.js đổ các hàng vào #robot-list, ẩn khi chưa có robot -->
                <div id="robot-panel" class="robot-panel" hidden>
                    <h3>Robot</h3>
                    <p class="hint">Chỉ nhóm CSP và Adversarial dùng nhiều robot, các nhóm khác chỉ dùng R1.</p>
                    <div id="robot-list" class="robot-list"></div>
                </div>
            </section>

            <!-- 2. Thuật toán -->
            <section class="menu-group">
                <h2>2. Thuật toán</h2>
                <select id="algorithm-select"></select>
            </section>

            <!-- 3. Chạy -->
            <section class="menu-group">
                <h2>3. Chạy</h2>
                <button id="run-btn" class="primary full">▶ Run</button>
                <div class="controls">
                    <button id="prev-btn">⏮ Prev</button>
                    <button id="pause-btn">⏸ Pause</button>
                    <button id="next-btn">Next ⏭</button>
                </div>
                <label class="speed">Tốc độ
                    <input type="range" id="speed-input" min="1" max="10" value="5">
                </label>
                <button id="reset-btn" class="full">Đặt lại</button>
            </section>
        </aside>

        <main class="stage">
            <div id="grid-area">
                <div id="grid"></div>
            </div>

            <!-- Chú thích loại ô -->
            <ul class="legend" id="legend">
                <li><span class="swatch swatch-e">E</span> Đất trống</li>
                <li><span class="swatch swatch-o">O</span> Vật cản</li>
                <li><span class="swatch swatch-h">H</span> Nguy hiểm</li>
                <li><span class="swatch swatch-v">V</span> Nạn nhân</li>
                <li id="legend-fog" hidden><span class="swatch swatch-fog">?</span> Sương mù</li>
            </ul>

            <!-- Dải thông báo: notice.js cập nhật -->
            <div id="notice" class="notice" role="status" aria-live="polite">
                <span id="notice-text"></span>
                <span id="step-counter"></span>
            </div>

            <section id="output-panel" class="output-panel" hidden>
                <h2>Chi tiết thực thi</h2>
                <pre id="output-text"></pre>
            </section>
        </main>
    </div>

    <script type="module" src="/js/main.js"></script>
</body>

</html>
```

- base.css:
```
* {
    box-sizing: border-box;
}

/* Đảm bảo thuộc tính hidden luôn ẩn được, kể cả khi phần tử có display riêng */
[hidden] {
    display: none !important;
}

body {
    margin: 0;
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
}

h2 {
    margin: 0;
    font-size: 14px;
    font-weight: 600;
}

h3 {
    margin: 0;
    font-size: 13px;
    font-weight: 600;
}

button,
input,
select {
    font: inherit;
}

button {
    padding: 8px 12px;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    background: var(--surface);
    color: var(--text);
    cursor: pointer;
}

button:hover:not(:disabled) {
    background: var(--neutral-100);
}

button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

button.primary {
    background: var(--primary);
    border-color: var(--primary);
    color: #fff;
}

button.primary:hover:not(:disabled) {
    background: var(--primary-dark);
}

input,
select {
    width: 100%;
    padding: 6px 8px;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    background: var(--surface);
    color: var(--text);
}

input[type="range"] {
    padding: 0;
    border: none;
    accent-color: var(--primary);
}

input[type="checkbox"] {
    width: auto;
    padding: 0;
    accent-color: var(--primary);
}

input:focus,
select:focus,
button:focus-visible {
    outline: 2px solid var(--primary);
    outline-offset: 1px;
}
```

- grid.css:
```
#grid {
    position: relative;
    display: grid;
    grid-template-columns: repeat(var(--cols), var(--cell-size));
    grid-template-rows: repeat(var(--rows), var(--cell-size));
}

.cell {
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: calc(var(--cell-size) * 0.35);
    font-weight: 600;
    user-select: none;
    transition: background-color 0.3s, box-shadow 0.3s, color 0.3s;
}

/* Viền vẽ bằng box-shadow để các ô kề nhau không bị viền đôi.
   Ô trong bản đồ (.cell.X) và ô trong chú thích (.swatch-x) dùng chung kiểu. */

/* E: đất trống */
.cell.E,
.swatch-e {
    background: var(--surface);
    color: var(--neutral-400);
    box-shadow: inset 0 0 0 1px var(--border);
}

/* O: vật cản */
.cell.O,
.swatch-o {
    background: var(--obstacle);
    color: #fff;
    box-shadow: inset 0 0 0 1px var(--obstacle);
}

/* H: khu vực nguy hiểm, nền xám nhạt sọc chéo */
.cell.H,
.swatch-h {
    background: repeating-linear-gradient(45deg,
            var(--neutral-300) 0 6px,
            var(--neutral-100) 6px 12px);
    color: var(--text);
    box-shadow: inset 0 0 0 1px var(--neutral-400);
}

/* V: nạn nhân chưa cứu */
.cell.V,
.swatch-v {
    background: var(--primary-light);
    color: var(--primary-dark);
    box-shadow: inset 0 0 0 1px var(--primary);
}

/* V đã cứu: nền trắng, viền và dấu ✓ màu primary */
.cell.V.rescued {
    background: var(--surface);
    color: var(--primary);
    box-shadow: inset 0 0 0 1px var(--primary);
}

/* Sương mù: ẩn loại ô thật, hiện dấu ? (đặt sau các loại ô để thắng khi trùng độ ưu tiên) */
.cell.fog,
.swatch-fog {
    background: var(--neutral-400);
    color: #fff;
    box-shadow: inset 0 0 0 1px var(--neutral-400);
}

/* Ô có robot: đẩy ký hiệu xuống góc để không bị icon robot che */
.cell.has-robot {
    align-items: flex-end;
    justify-content: flex-end;
    padding: 2px 5px;
    font-size: calc(var(--cell-size) * 0.2);
}

#grid.editable .cell {
    cursor: pointer;
}

#grid.editable .cell:hover {
    box-shadow: inset 0 0 0 2px var(--primary);
}

/* Hiệu ứng ngắn khi cứu nạn nhân: vòng sáng primary lan ra rồi tắt */
@keyframes rescue-pulse {
    from {
        box-shadow: inset 0 0 0 1px var(--primary),
            0 0 0 0 color-mix(in srgb, var(--primary) 45%, transparent);
    }

    to {
        box-shadow: inset 0 0 0 1px var(--primary),
            0 0 0 calc(var(--cell-size) * 0.3) color-mix(in srgb, var(--primary) 0%, transparent);
    }
}

.cell.rescue-anim {
    position: relative;
    z-index: 1;
    animation: rescue-pulse calc(var(--move-duration, 0.3s) * 1.5) ease-out;
}

/* Robot và tác nhân hiểm họa nằm đè lên bản đồ, di chuyển bằng --row / --col */
.robot,
.hazard-agent {
    position: absolute;
    top: 0;
    left: 0;
    z-index: 2;
    width: var(--cell-size);
    height: var(--cell-size);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: calc(var(--cell-size) * 0.55);
    pointer-events: none;
    transform: translate(calc(var(--col, 0) * var(--cell-size)),
            calc(var(--row, 0) * var(--cell-size)));
    transition: transform var(--move-duration, 0.3s) ease;
}

/* Nhãn R1, R2... ở góc trên trái ô để phân biệt các robot */
.robot-label {
    position: absolute;
    top: 2px;
    left: 4px;
    font-size: calc(var(--cell-size) * 0.2);
    font-weight: 700;
    line-height: 1;
    color: var(--primary-dark);
}

/* Tác nhân hiểm họa: icon neutral rất đậm, khác robot */
.hazard-agent {
    color: var(--text);
}

/* Chú thích loại ô, nằm dưới bản đồ */
.legend {
    flex-shrink: 0;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 6px 16px;
    margin: 0 24px 12px;
    padding: 0;
    list-style: none;
    font-size: 13px;
    color: var(--text-muted);
}

.legend li {
    display: flex;
    align-items: center;
    gap: 6px;
}

.swatch {
    width: 20px;
    height: 20px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 600;
}

/* Dải thông báo: lỗi nhập liệu, kết quả chạy, bộ đếm bước */
.notice {
    flex-shrink: 0;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    min-height: 42px;
    margin: 0 24px 24px;
    padding: 10px 14px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    font-size: 14px;
}

#step-counter {
    color: var(--text-muted);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
}
```

- layout.css:
```
body {
    display: flex;
    flex-direction: column;
    height: 100vh;
}

.header {
    padding: 12px 20px;
    font-size: 18px;
    font-weight: 600;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
}

.app {
    flex: 1;
    display: flex;
    min-height: 0;
}

/* Menu dài hơn khi có danh sách robot nên cuộn dọc được */
.menu {
    width: 280px;
    flex-shrink: 0;
    padding: 16px;
    overflow-y: auto;
    background: var(--surface);
    border-right: 1px solid var(--border);
}

/* Vùng bản đồ: bản đồ ở trên, chú thích và dải thông báo xếp dưới */
.stage {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
}

/* Vùng đo kích thước để bản đồ co giãn cho vừa, bản đồ căn giữa trong này */
#grid-area {
    flex: 1;
    min-height: 0;
    margin: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
}
```

- menu.css:
```
.menu-group+.menu-group {
    margin-top: 24px;
    padding-top: 24px;
    border-top: 1px solid var(--border);
}

.menu-group>*+* {
    margin-top: 10px;
}

.full {
    width: 100%;
}

.field-row {
    display: flex;
    gap: 8px;
}

.field-row label {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4px;
    font-size: 13px;
    color: var(--text-muted);
}

.hint {
    font-size: 13px;
    color: var(--text-muted);
}

/* 6 công cụ vẽ: E O H / V Robot Hiểm họa */
.brush-group {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 6px;
}

.brush.active {
    background: var(--primary-light);
    border-color: var(--primary);
    color: var(--primary-dark);
}

/* Danh sách robot: mỗi robot một hàng */
.robot-panel h3 {
    color: var(--text-muted);
}

.robot-panel .hint {
    margin-top: 4px;
}

.robot-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-top: 8px;
}

.robot-row {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
}

.robot-name {
    width: 26px;
    flex-shrink: 0;
    font-weight: 600;
    color: var(--primary-dark);
}

.robot-field {
    display: flex;
    align-items: center;
    gap: 4px;
    color: var(--text-muted);
    white-space: nowrap;
}

.robot-field input[type="number"] {
    width: 60px;
    padding: 4px 6px;
}

/* Khi phát lại: "pin còn lại / pin ban đầu" thay cho ô nhập pin */
.robot-battery-text {
    color: var(--text);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
}

.controls {
    display: flex;
    gap: 6px;
}

.controls button {
    flex: 1;
    padding: 8px 4px;
    font-size: 13px;
}

.speed {
    display: block;
    font-size: 13px;
    color: var(--text-muted);
}
```

- theme.css:
```
:root {
    --primary: #2563EB;
    --primary-dark: #1D4ED8;
    --primary-light: #DBEAFE;

    --bg: #FAFAFA;
    --surface: #FFFFFF;
    --border: #E5E5E5;
    --neutral-100: #F5F5F5;
    --neutral-300: #D4D4D4;
    --neutral-400: #A3A3A3;
    --text: #171717;
    --text-muted: #737373;
    --obstacle: #262626;

    --radius: 8px;
}
```

- api.js:
```
async function request(url, options) {
    const res = await fetch(url, options);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Lỗi không xác định");
    return data;
}

export function fetchAlgorithms() {
    return request("/api/algorithms");
}

/** Đổi robot sang đúng tên trường của hợp đồng dữ liệu (snake_case) rồi gửi lên. */
export function runAlgorithm(algorithm, grid, robots, hazard) {
    return request("/api/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            algorithm,
            grid,
            robots: robots.map((r) => ({
                id: r.id,
                start: r.start,
                battery: r.battery,
                can_enter_hazard: r.canEnterHazard,
            })),
            hazard,
        }),
    });
}
```

- grid-view.js:
```
const gridEl = document.getElementById("grid");
const areaEl = document.getElementById("grid-area");
const legendFogEl = document.getElementById("legend-fog");

const ROBOT_ICON = "🤖";
const HAZARD_ICON = "⚠\uFE0E"; // \uFE0E: hiện dạng chữ đơn sắc để nhận màu từ CSS
const MAX_CELL = 80; // bản đồ nhỏ thì ô không phình quá to

let rows = 0;
let cols = 0;
let cellEls = [];
const robotEls = new Map(); // robot id -> phần tử trên bản đồ
let hazardEl = null;

export function init(onCellClick) {
    gridEl.addEventListener("click", (e) => {
        const cell = e.target.closest(".cell");
        if (cell) onCellClick(Number(cell.dataset.row), Number(cell.dataset.col));
    });
    new ResizeObserver(fitSize).observe(areaEl);
}

function fitSize() {
    if (!rows) return;
    const size = Math.floor(
        Math.min(areaEl.clientWidth / cols, areaEl.clientHeight / rows, MAX_CELL)
    );
    gridEl.style.setProperty("--cell-size", `${size}px`);
}

function build(newRows, newCols) {
    rows = newRows;
    cols = newCols;
    cellEls = [];
    robotEls.clear();
    hazardEl = null;
    gridEl.replaceChildren();
    gridEl.style.setProperty("--rows", rows);
    gridEl.style.setProperty("--cols", cols);
    for (let r = 0; r < rows; r++) {
        const line = [];
        for (let c = 0; c < cols; c++) {
            const el = document.createElement("div");
            el.dataset.row = r;
            el.dataset.col = c;
            gridEl.append(el);
            line.push(el);
        }
        cellEls.push(line);
    }
    fitSize();
}

// Đặt vị trí trước khi gắn vào bản đồ, để phần tử mới không "trượt" từ góc trên trái
function place(el, pos) {
    el.style.setProperty("--row", pos[0]);
    el.style.setProperty("--col", pos[1]);
}

function syncRobots(robots) {
    const ids = new Set(robots.map((r) => r.id));
    for (const [id, el] of robotEls) {
        if (!ids.has(id)) {
            el.remove();
            robotEls.delete(id);
        }
    }
    for (const robot of robots) {
        let el = robotEls.get(robot.id);
        if (el) {
            place(el, robot.pos);
            continue;
        }
        el = document.createElement("div");
        el.className = "robot";
        const label = document.createElement("span");
        label.className = "robot-label";
        label.textContent = robot.id;
        el.append(label, ROBOT_ICON);
        place(el, robot.pos);
        gridEl.append(el);
        robotEls.set(robot.id, el);
    }
}

function syncHazard(hazard) {
    if (!hazard) {
        hazardEl?.remove();
        hazardEl = null;
        return;
    }
    if (!hazardEl) {
        hazardEl = document.createElement("div");
        hazardEl.className = "hazard-agent";
        hazardEl.textContent = HAZARD_ICON;
        place(hazardEl, hazard);
        gridEl.append(hazardEl);
    } else {
        place(hazardEl, hazard);
    }
}

/**
 * cells:   bản đồ gốc (E/O/H/V)
 * rescued: [row][col] = true nếu nạn nhân ở ô đó đã được cứu
 * hidden:  [row][col] = true nếu ô còn sương mù, hoặc null nếu không có sương mù
 * robots:  [{ id, pos }], hazard: [row, col] hoặc null
 * pulse:   [row, col] ô vừa cứu (chạy hiệu ứng), hoặc null
 */
export function render({ cells, rescued, hidden, robots, hazard, editable, moveDuration, pulse }) {
    if (cells.length !== rows || cells[0].length !== cols) {
        build(cells.length, cells[0].length);
    }
    const occupied = new Set(robots.map((r) => `${r.pos[0]},${r.pos[1]}`));
    for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
            const fogged = hidden !== null && hidden[r][c];
            // Ô bị sương mù bỏ luôn class loại ô, để không lộ loại ô thật
            let className = fogged
                ? "cell fog"
                : `cell ${cells[r][c]}${rescued[r][c] ? " rescued" : ""}`;
            if (occupied.has(`${r},${c}`)) className += " has-robot";
            if (pulse && pulse[0] === r && pulse[1] === c) className += " rescue-anim";
            cellEls[r][c].className = className;
            cellEls[r][c].textContent = fogged ? "?" : rescued[r][c] ? "✓" : cells[r][c];
        }
    }
    syncRobots(robots);
    syncHazard(hazard);
    gridEl.style.setProperty("--move-duration", `${moveDuration}ms`);
    gridEl.classList.toggle("editable", editable);
    legendFogEl.hidden = hidden === null;
}
```

- main.js:
```
import { state, subscribe, notify, createGrid, paintCell, isEditable } from "./store.js";
import { stateAt, speedToDelay } from "./player.js";
import * as gridView from "./grid-view.js";
import * as robotPanel from "./robot-panel.js";
import * as menu from "./menu.js";
import * as notice from "./notice.js";
import * as outputView from "./output-view.js";

let lastResult = null;
let lastIndex = 0;

/** Ô vừa cứu nếu lần vẽ này là "tiến đúng 1 bước" (Previous hoặc vẽ lại thì không có hiệu ứng). */
function rescuePulse(s) {
    const forward = s.result && s.result === lastResult && s.index === lastIndex + 1;
    const step = forward ? s.steps[lastIndex] : null;
    return step && step.type === "rescue" ? step.at : null;
}

function render(s) {
    const playing = Boolean(s.mode === "playing" && s.result);
    const view = stateAt(
        { cells: s.cells, robots: s.robots, hazard: playing ? s.runHazard : s.hazard },
        playing ? s.steps : [],
        playing ? s.index : 0,
        playing && Boolean(s.result.fog)
    );

    gridView.render({
        ...view,
        editable: isEditable(s),
        // Ở Setup không animation, để robot không "trượt" khi đặt hoặc xóa robot khác
        moveDuration: s.mode === "setup" ? 0 : Math.min(300, speedToDelay(s.speed) * 0.8),
        pulse: rescuePulse(s),
    });
    robotPanel.render(s, view);
    menu.render(s);
    notice.render(s);
    outputView.render(s);

    lastResult = s.result;
    lastIndex = s.index;
}

async function start() {
    subscribe(render);
    gridView.init((row, col) => {
        if (!isEditable(state)) return;
        state.error = paintCell(row, col);
        notify();
    });
    createGrid(state.rows, state.cols);
    await menu.init();
    notify();
}

start();
```

- menu.js:
```
import { state, notify, createGrid, isEditable, MAX_SIZE } from "./store.js";
import * as player from "./player.js";
import { fetchAlgorithms, runAlgorithm } from "./api.js";

const ADVERSARIAL = "adversarial"; // id nhóm thuật toán cần tác nhân hiểm họa

const $ = (id) => document.getElementById(id);
const el = {
    rows: $("rows-input"),
    cols: $("cols-input"),
    create: $("create-btn"),
    algorithm: $("algorithm-select"),
    run: $("run-btn"),
    prev: $("prev-btn"),
    pause: $("pause-btn"),
    next: $("next-btn"),
    speed: $("speed-input"),
    reset: $("reset-btn"),
};
const brushButtons = document.querySelectorAll(".brush");

export async function init() {
    el.rows.max = MAX_SIZE;
    el.cols.max = MAX_SIZE;
    el.rows.value = state.rows;
    el.cols.value = state.cols;
    el.speed.value = state.speed;

    el.create.addEventListener("click", onCreate);
    brushButtons.forEach((btn) =>
        btn.addEventListener("click", () => {
            state.brush = btn.dataset.brush;
            notify();
        })
    );
    el.algorithm.addEventListener("change", () => {
        state.algorithmId = el.algorithm.value;
    });
    el.run.addEventListener("click", onRun);
    el.prev.addEventListener("click", player.prev);
    el.pause.addEventListener("click", player.toggle);
    el.next.addEventListener("click", player.next);
    el.speed.addEventListener("input", () => player.setSpeed(Number(el.speed.value)));
    el.reset.addEventListener("click", onReset);

    try {
        const data = await fetchAlgorithms();
        state.groups = data.groups;
        fillAlgorithms(data.groups);
    } catch (err) {
        state.error = `Lỗi: ${err.message}`;
    }
}

function fillAlgorithms(groups) {
    el.algorithm.replaceChildren();
    for (const group of groups) {
        const optgroup = document.createElement("optgroup");
        optgroup.label = group.name;
        for (const algo of group.algorithms) {
            const option = document.createElement("option");
            option.value = algo.id;
            option.textContent = algo.name;
            optgroup.append(option);
        }
        el.algorithm.append(optgroup);
    }
    state.algorithmId = el.algorithm.value || null;
}

function onCreate() {
    const rows = Number(el.rows.value);
    const cols = Number(el.cols.value);
    const valid = (n) => Number.isInteger(n) && n >= 1 && n <= MAX_SIZE;
    if (!valid(rows) || !valid(cols)) {
        // Vượt giới hạn thì không tạo lưới, chỉ báo ngắn ở dải thông báo
        state.error = `Số hàng và số cột phải từ 1 đến ${MAX_SIZE}.`;
        notify();
        return;
    }
    createGrid(rows, cols);
    notify();
}

async function onRun() {
    const group = state.groups.find((g) => g.algorithms.some((a) => a.id === state.algorithmId));
    const adversarial = group?.id === ADVERSARIAL;
    if (adversarial && !state.hazard) {
        state.error = "Nhóm Adversarial cần tác nhân hiểm họa: chọn công cụ ⚠ rồi click vào một ô để đặt.";
        notify();
        return;
    }
    // Nhóm khác không dùng tác nhân hiểm họa: không gửi và không vẽ khi phát lại
    const hazard = adversarial ? state.hazard : null;

    state.error = "";
    state.busy = true;
    notify();

    let result = null;
    try {
        result = await runAlgorithm(state.algorithmId, state.cells, state.robots, hazard);
    } catch (err) {
        state.error = `Lỗi: ${err.message}`;
    }
    state.busy = false;

    if (result) {
        state.result = result;
        state.runHazard = hazard;
        state.mode = "playing";
        player.load(result.steps);
        player.play();
    }
    notify();
}

function onReset() {
    player.reset();
    state.mode = "setup";
    state.result = null;
    state.runHazard = null;
    state.error = "";
    notify();
}

export function render(s) {
    const editable = isEditable(s);
    const playing = s.mode === "playing";

    el.rows.disabled = !editable;
    el.cols.disabled = !editable;
    el.create.disabled = !editable;
    el.algorithm.disabled = !editable;
    el.run.disabled = !editable || !s.algorithmId || s.robots.length === 0;
    brushButtons.forEach((btn) => {
        btn.disabled = !editable;
        btn.classList.toggle("active", btn.dataset.brush === s.brush);
    });

    // Previous / Next chỉ dùng khi đang Pause hoặc đã chạy xong
    el.prev.disabled = !playing || s.isPlaying || s.index === 0;
    el.next.disabled = !playing || s.isPlaying || s.index >= s.steps.length;
    el.pause.disabled = !playing || s.steps.length === 0;
    el.pause.textContent = playing && !s.isPlaying ? "▶ Resume" : "⏸ Pause";
    el.reset.disabled = !playing;
}
```

- notice.js:
```
const textEl = document.getElementById("notice-text");
const counterEl = document.getElementById("step-counter");

/** Dải thông báo dưới bản đồ: lỗi / gợi ý / kết quả bên trái, bộ đếm bước bên phải. */
export function render(s) {
    const playing = s.mode === "playing" && s.result;

    let text = "";
    if (s.error) {
        text = s.error;
    } else if (s.busy) {
        text = "Đang chạy thuật toán…";
    } else if (playing) {
        // Chỉ hiện message của backend khi đã phát xong (hoặc ngay nếu không có bước nào)
        if (s.index >= s.steps.length) text = s.result.message;
    } else if (s.robots.length === 0) {
        text = "Chưa có robot: chọn công cụ 🤖 rồi click vào một ô để đặt.";
    }

    textEl.textContent = text;
    counterEl.textContent = playing ? `Bước ${s.index} / ${s.steps.length}` : "";
}
```

- output-view.js:
```
const panelEl = document.getElementById("output-panel");
const textEl = document.getElementById("output-text");

let lastText = null;

/** Chuyển danh sách steps thành văn bản, mỗi bước một dòng: "Bước 3: R1 đi tới (0, 1), pin còn 19". */
function describeSteps(steps) {
    const lines = [];
    steps.forEach((step, i) => {
        // Số bước là vị trí thật trong steps, khớp với bộ đếm ở dải thông báo
        const no = `Bước ${i + 1}`;
        if (step.type === "move") {
            const battery = step.battery === undefined ? "" : `, pin còn ${step.battery}`;
            lines.push(`${no}: ${step.robot_id} đi tới (${step.to[0]}, ${step.to[1]})${battery}`);
        } else if (step.type === "rescue") {
            lines.push(`${no}: ${step.robot_id} cứu nạn nhân tại (${step.at[0]}, ${step.at[1]})`);
        } else if (step.type === "reveal") {
            lines.push(`${no}: ${step.robot_id} nhìn thấy ${step.cells.length} ô`);
        } else if (step.type === "hazard_move") {
            lines.push(`${no}: Hiểm họa đi tới (${step.to[0]}, ${step.to[1]})`);
        }
        // loại bước chưa biết: bỏ qua
    });
    return lines.join("\n");
}

export function render(s) {
    const playing = s.mode === "playing" && s.result;
    panelEl.hidden = !playing;
    if (!playing) {
        lastText = null;
        return;
    }

    // Thuật toán có output riêng (vd: conditional plan, bảng phân công) thì hiện nguyên văn,
    // không thì tự sinh từ steps
    const text = s.result.output ?? describeSteps(s.steps);

    // Chỉ cập nhật khi đổi nội dung, để không reset thanh cuộn mỗi bước phát lại
    if (text === lastText) return;
    lastText = text;
    textEl.textContent = text || "Robot không thực hiện bước nào.";
}
```

- player.js:
```
import { state, notify } from "./store.js";

let timer = null;

// speed 1..10 -> 1000ms..100ms mỗi bước
export function speedToDelay(speed) {
    return 1100 - speed * 100;
}

/**
 * Trạng thái sau khi áp dụng steps[0..index-1] lên trạng thái ban đầu.
 * setup = { cells, robots, hazard }: dữ liệu lúc setup, không bị sửa.
 * fog = true thì lúc đầu mọi ô bị che, các bước "reveal" gỡ dần.
 */
export function stateAt(setup, steps, index, fog) {
    const rows = setup.cells.length;
    const cols = setup.cells[0].length;
    const rescued = Array.from({ length: rows }, () => Array(cols).fill(false));
    const hidden = fog ? Array.from({ length: rows }, () => Array(cols).fill(true)) : null;
    const robots = setup.robots.map((r) => ({ id: r.id, pos: [...r.start], battery: r.battery }));
    let hazard = setup.hazard ? [...setup.hazard] : null;

    for (let i = 0; i < index; i++) {
        const step = steps[i];
        if (step.type === "move") {
            const robot = robots.find((r) => r.id === step.robot_id);
            if (robot) {
                robot.pos = step.to;
                robot.battery = step.battery ?? robot.battery;
            }
        } else if (step.type === "rescue") {
            rescued[step.at[0]][step.at[1]] = true;
        } else if (step.type === "reveal") {
            if (hidden) {
                for (const [r, c] of step.cells) {
                    if (hidden[r]?.[c] !== undefined) hidden[r][c] = false;
                }
            }
        } else if (step.type === "hazard_move") {
            hazard = step.to;
        }
        // loại bước chưa biết: bỏ qua
    }
    return { cells: setup.cells, rescued, hidden, robots, hazard };
}

function startTimer() {
    stopTimer();
    timer = setInterval(tick, speedToDelay(state.speed));
    state.isPlaying = true;
}

function stopTimer() {
    clearInterval(timer);
    timer = null;
    state.isPlaying = false;
}

function tick() {
    state.index++;
    if (state.index >= state.steps.length) stopTimer();
    notify();
}

export function load(steps) {
    stopTimer();
    state.steps = steps;
    state.index = 0;
}

export function play() {
    if (state.steps.length === 0) return;
    if (state.index >= state.steps.length) state.index = 0;
    startTimer();
    notify();
}

export function pause() {
    stopTimer();
    notify();
}

export function toggle() {
    if (state.isPlaying) pause();
    else play();
}

export function next() {
    stopTimer();
    if (state.index < state.steps.length) state.index++;
    notify();
}

export function prev() {
    stopTimer();
    if (state.index > 0) state.index--;
    notify();
}

export function setSpeed(speed) {
    state.speed = speed;
    if (state.isPlaying) startTimer(); // đặt lại timer theo tốc độ mới
    notify();
}

export function reset() {
    stopTimer();
    state.steps = [];
    state.index = 0;
}
```

- robot-panel.js:
```
import { MAX_BATTERY } from "./store.js";

const panelEl = document.getElementById("robot-panel");
const listEl = document.getElementById("robot-list");

let builtKey = null;     // danh sách chỉ dựng lại khi đổi chế độ hoặc đổi tập robot
let batteryTexts = [];   // khi phát lại: chỗ hiện "pin còn lại / pin ban đầu" của từng robot

const clampBattery = (value) => Math.min(MAX_BATTERY, Math.max(1, parseInt(value) || 1));

function create(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
}

function build(robots, playing) {
    listEl.replaceChildren();
    batteryTexts = [];
    for (const robot of robots) {
        const row = create("div", "robot-row");
        row.append(create("span", "robot-name", robot.id));

        const batteryField = create(playing ? "div" : "label", "robot-field");
        batteryField.append("Pin ");
        if (playing) {
            const text = create("span", "robot-battery-text");
            batteryTexts.push(text);
            batteryField.append(text);
        } else {
            const input = document.createElement("input");
            input.type = "number";
            input.min = 1;
            input.max = MAX_BATTERY;
            input.value = robot.battery;
            // Gõ dở thì chỉ lưu giá trị đã giới hạn, không vẽ lại ô nhập (tránh mất con trỏ)
            input.addEventListener("input", () => {
                robot.battery = clampBattery(input.value);
            });
            input.addEventListener("change", () => {
                robot.battery = clampBattery(input.value);
                input.value = robot.battery;
            });
            batteryField.append(input);
        }

        const hazardField = create("label", "robot-field");
        hazardField.title = "Được phép đi vào khu vực nguy hiểm (ô H)";
        const check = document.createElement("input");
        check.type = "checkbox";
        check.checked = robot.canEnterHazard;
        check.disabled = playing;
        check.addEventListener("change", () => {
            robot.canEnterHazard = check.checked;
        });
        hazardField.append(check, "Vào ô H");

        row.append(batteryField, hazardField);
        listEl.append(row);
    }
}

/** view.robots: vị trí và pin còn lại của từng robot tại bước đang xem (từ player.stateAt). */
export function render(s, view) {
    const playing = s.mode === "playing";
    panelEl.hidden = s.robots.length === 0;

    const key = `${playing}|${s.robots.map((r) => r.id).join(",")}`;
    if (key !== builtKey) {
        build(s.robots, playing);
        builtKey = key;
    }

    if (playing) {
        view.robots.forEach((robot, i) => {
            batteryTexts[i].textContent = `${robot.battery} / ${s.robots[i].battery}`;
        });
    }
}
```

- store.js:
```
export const MAX_SIZE = 10;      // bản đồ tối đa 10x10
export const MAX_VICTIMS = 5;    // số nạn nhân tối đa trên bản đồ
export const MAX_BATTERY = 99;   // pin nhập tối đa
export const DEFAULT_BATTERY = 30;

export const state = {
    rows: 6,
    cols: 6,
    cells: [],          // bản đồ GỐC lúc setup ("E" | "O" | "H" | "V"), animation không bao giờ sửa nó
    robots: [],         // [{ id: "R1", start: [row, col], battery: 30, canEnterHazard: true }]
    hazard: null,       // [row, col] hoặc null: vị trí tác nhân hiểm họa lúc setup
    brush: "V",         // "E" | "O" | "H" | "V" | "R" (robot) | "A" (tác nhân hiểm họa)
    groups: [],         // các nhóm thuật toán lấy từ backend
    algorithmId: null,
    mode: "setup",      // "setup" | "playing"
    busy: false,        // đang chờ backend trả kết quả
    steps: [],
    index: 0,
    isPlaying: false,
    speed: 5,
    result: null,       // { status, message, fog, output?, steps } trả về từ backend
    runHazard: null,    // hazard đã gửi lên backend ở lần Run hiện tại
    error: "",
};

const listeners = [];

export function subscribe(listener) {
    listeners.push(listener);
}

export function notify() {
    listeners.forEach((listener) => listener(state));
}

/** Chỉ cho chỉnh bản đồ khi đang Setup và không chờ backend. */
export function isEditable(s = state) {
    return s.mode === "setup" && !s.busy;
}

export function createGrid(rows, cols) {
    state.rows = rows;
    state.cols = cols;
    state.cells = Array.from({ length: rows }, () => Array(cols).fill("E"));
    state.robots = [];
    state.hazard = null;
    state.error = "";
}

function countVictims() {
    return state.cells.flat().filter((cell) => cell === "V").length;
}

function robotIndexAt(row, col) {
    return state.robots.findIndex((r) => r.start[0] === row && r.start[1] === col);
}

/** Xóa robot thì đánh lại id liên tục (R1, R2, ...), nên robots[0] luôn là R1. */
function renumberRobots() {
    state.robots.forEach((robot, i) => {
        robot.id = `R${i + 1}`;
    });
}

/** Áp công cụ vẽ hiện tại lên một ô. Trả về thông báo lỗi ngắn, hoặc "" nếu thành công. */
export function paintCell(row, col) {
    const brush = state.brush;
    const robotIndex = robotIndexAt(row, col);
    const hazardHere = state.hazard && state.hazard[0] === row && state.hazard[1] === col;
    const isWall = state.cells[row][col] === "O";

    if (brush === "R") {
        if (robotIndex >= 0) {
            state.robots.splice(robotIndex, 1);
            renumberRobots();
            return "";
        }
        if (isWall) return "Không thể đặt robot lên vật cản.";
        state.robots.push({
            id: "",
            start: [row, col],
            battery: DEFAULT_BATTERY,
            canEnterHazard: true,
        });
        renumberRobots();
        return "";
    }

    if (brush === "A") {
        if (hazardHere) {
            state.hazard = null;
            return "";
        }
        if (isWall) return "Không thể đặt tác nhân hiểm họa lên vật cản.";
        state.hazard = [row, col];
        return "";
    }

    // E / O / H / V
    if (brush === "O") {
        if (robotIndex >= 0) return "Không thể đặt vật cản lên ô đang có robot.";
        if (hazardHere) return "Không thể đặt vật cản lên ô đang có tác nhân hiểm họa.";
    }
    if (brush === "V" && state.cells[row][col] !== "V" && countVictims() >= MAX_VICTIMS) {
        return `Tối đa ${MAX_VICTIMS} nạn nhân.`;
    }
    state.cells[row][col] = brush;
    return "";
}
```

