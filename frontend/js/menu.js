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