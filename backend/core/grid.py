EMPTY = "E"
OBSTACLE = "O"
HAZARD = "H"
VICTIM = "V"

# Chi phí (pin) khi đi vào ô H. Ô E và V tốn 1.
HAZARD_COST = 5

# Thứ tự cố định: lên, xuống, phải, trái
DIRECTIONS = [(-1, 0), (1, 0), (0, 1), (0, -1)]


class Grid:
    def __init__(self, cells):
        # Copy để không làm hỏng dữ liệu gốc của người gọi
        self.cells = [list(row) for row in cells]
        self.rows = len(self.cells)
        self.cols = len(self.cells[0]) if self.rows else 0

    def get(self, pos):
        row, col = pos
        return self.cells[row][col]

    def in_bounds(self, pos):
        row, col = pos
        return 0 <= row < self.rows and 0 <= col < self.cols

    def cost(self, pos):
        """Pin tốn khi đi vào ô này."""
        return HAZARD_COST if self.get(pos) == HAZARD else 1

    def can_enter(self, pos, can_enter_hazard=True):
        """Robot có đi vào được ô này không (không phải O; không phải H nếu thiếu năng lực)."""
        if not self.in_bounds(pos):
            return False
        cell = self.get(pos)
        if cell == OBSTACLE:
            return False
        if cell == HAZARD and not can_enter_hazard:  # noqa: SIM103
            return False
        return True

    def neighbors(self, pos, can_enter_hazard=True):
        """Các ô kề (4 hướng) mà robot đi vào được, theo thứ tự DIRECTIONS."""
        row, col = pos
        result = []
        for d_row, d_col in DIRECTIONS:
            nxt = (row + d_row, col + d_col)
            if self.can_enter(nxt, can_enter_hazard):
                result.append(nxt)
        return result

    def victims(self):
        """Vị trí các nạn nhân, quét theo hàng từ trên xuống, trái sang phải."""
        return [
            (r, c)
            for r in range(self.rows)
            for c in range(self.cols)
            if self.cells[r][c] == VICTIM
        ]

    def count_victims(self):
        return len(self.victims())
