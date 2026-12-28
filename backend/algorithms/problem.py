class Problem:
    """Bài toán "1 robot đi cứu hết nạn nhân" cho Uninformed + Informed.

    State = (pos, victims, battery): vị trí robot, frozenset nạn nhân còn lại, pin còn lại.
    """

    def __init__(self, grid, robot):
        self.grid = grid
        self.robot = robot

    @property
    def initial_state(self):
        return (
            tuple(self.robot.start),
            frozenset(self.grid.victims()),
            self.robot.battery,
        )

    def is_goal(self, state):
        return len(state[1]) == 0

    def actions(self, state):
        """Cứu ô đang đứng (nếu có nạn nhân), rồi đi lên, xuống, phải, trái nếu đủ pin."""
        pos, victims, battery = state
        result = []
        if pos in victims:
            result.append(("rescue", pos))
        for nxt in self.grid.neighbors(pos, self.robot.can_enter_hazard):
            if self.grid.cost(nxt) <= battery:
                result.append(("move", nxt))
        return result

    def result(self, state, action):
        pos, victims, battery = state
        kind, target = action
        if kind == "rescue":
            return (pos, victims - {pos}, battery)
        return (target, victims, battery - self.grid.cost(target))

    def step_cost(self, state, action):
        kind, target = action
        if kind == "rescue":
            return 0
        return self.grid.cost(target)

    def heuristic(self, state):
        """h = Manhattan đến nạn nhân gần nhất + (số nạn nhân còn lại - 1)."""
        pos, victims, _ = state
        if not victims:
            return 0
        nearest = min(abs(pos[0] - v[0]) + abs(pos[1] - v[1]) for v in victims)
        return nearest + len(victims) - 1
