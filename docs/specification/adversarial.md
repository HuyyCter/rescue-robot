# Đặc tả nhóm Adversarial: Minimax (kèm luật chơi dùng chung)

> Mã giả gốc: `adversarial-pseudo-code.md`. Code nền: `adversarial/game.py` đã có.
> **Trạng thái: chờ nhóm duyệt.** Mục 3 thay đổi `game.py` nên ảnh hưởng cả Expectimax và Alpha-Beta.

## 1. Bài toán
Đội robot (MAX) cứu nạn nhân, tác nhân hiểm họa (MIN) tìm cách chặn và bắt robot. Dùng mọi robot và `hazard`.

## 2. Luật chơi
- Một vòng: R1, R2..., rồi hiểm họa. Mỗi lượt đi sang 1 ô kề hoặc đứng yên.
- Robot không qua ô O, không qua ô H nếu thiếu năng lực. Đi tốn pin (E, V = 1; H = 5), đứng yên không tốn.
- Robot vào ô nạn nhân thì cứu luôn.
- Hiểm họa không qua ô O, đi được ô H. Không được đi vào hay đứng lại trên ô còn nạn nhân. Nếu được đặt sẵn trên ô nạn nhân thì phải rời đi ở lượt đầu tiên được đi (trừ khi bị kẹt).
- Trùng ô với hiểm họa thì robot bị loại.
- Kết thúc khi: hết nạn nhân, không robot nào còn đi được, hoặc đủ `MAX_ROUNDS` vòng.

## 3. Thay đổi so với `game.py` hiện tại

| Mục | Hiện tại | Đổi thành |
|---|---|---|
| Tốc độ hiểm họa | Đi mỗi vòng | 2 vòng 1 lần (`HAZARD_EVERY = 2`), đi ở vòng thứ 2, 4, 6... |
| `MAX_ROUNDS` | 100 | 50 |
| Ô nạn nhân | Hiểm họa đứng được | Hiểm họa không được đứng |
| `evaluate` | Chỉ xét khoảng cách | Khoảng cách lớn hơn pin còn lại thì tính là `UNREACHABLE` |

Vòng hiểm họa không được đi: `actions` chỉ trả về ô đang đứng.

## 4. Minimax (`minimax.py`)

Các hàm `minimax_search`, `max_value`, `min_value` bám mã giả, trả về cặp `(utility, move)`.

| Mã giả | Code |
|---|---|
| `game.TO-MOVE(state)` | `state.turn`; `game.is_hazard_turn(state)` là lượt MIN |
| `game.ACTIONS`, `game.RESULT` | `game.actions`, `game.result` |
| `game.IS-TERMINAL` | `game.is_terminal` |
| `game.UTILITY(state, player)` | `game.evaluate(state)`, luôn tính theo phe robot |

Hòa điểm thì giữ action đứng trước (`>` và `<` như mã giả). Thứ tự: lên, xuống, phải, trái, đứng yên.

### 4.1. Chỗ lệch mã giả (ghi chú rõ trong code)
1. **Giới hạn độ sâu:** hết độ sâu thì trả `evaluate(state)` như ở trạng thái kết thúc. Độ sâu tính theo vòng, giảm sau lượt hiểm họa: 1 robot = 3, 2 robot = 2, từ 3 robot = 1.
2. **Nhiều robot:** `max_value` gọi tiếp `max_value` khi lượt kế vẫn là robot. Với 1 robot thì MAX, MIN luân phiên đúng mã giả.

## 5. `run()` và ghi bước
1. `hazard` là `None` thì trả `False`.
2. Robot xuất phát trên nạn nhân thì ghi `rescue`.
3. Lặp đến khi kết thúc: đến lượt ai thì gọi `minimax_search` cho người đó. Hiểm họa cũng đi **nước tối ưu** của MIN, không ngẫu nhiên.
4. Robot đổi ô: ghi `move`, cứu được thì ghi `rescue`. Hiểm họa đổi ô: ghi `hazard_move`.
5. Trả `True` nếu hết nạn nhân. Thất bại vẫn giữ các bước đã đi.

- `id = "minimax"`, `name = "Minimax"`, `group = "adversarial"`.
- Không gọi `set_output`, để bảng "Chi tiết thực thi" hiện từng bước.
- Không dùng ngẫu nhiên, nên cùng bản đồ luôn ra cùng kết quả.

## 6. Giới hạn đã biết
- Robot bị bắt vẫn còn icon trên bản đồ (chưa có loại bước cho việc này, không sửa frontend).
- Robot có thể đi qua đi lại khi không tiến gần được nạn nhân.
- Nhìn trước ít vòng nên không đảm bảo thắng dù có đường thắng.
- Càng nhiều robot càng chậm.

## 7. Liên quan thuật toán khác
- **Alpha-Beta:** cùng luật, cùng độ sâu thì phải chọn cùng nước đi với Minimax, chỉ nhanh hơn.
- **Expectimax:** giữ nguyên nước đi ngẫu nhiên của hiểm họa, dùng chung luật ở mục 2 và 3.