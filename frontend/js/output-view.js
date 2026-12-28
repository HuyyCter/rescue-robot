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