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