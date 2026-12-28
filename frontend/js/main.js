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