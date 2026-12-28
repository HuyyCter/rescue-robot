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