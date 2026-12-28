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