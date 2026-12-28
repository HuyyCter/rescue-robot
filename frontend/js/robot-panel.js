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