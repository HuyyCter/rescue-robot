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