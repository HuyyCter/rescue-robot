"""Phần dùng chung cho Partially Observable và No Observation.

State vật lý = (pos, victims), KHÔNG có pin (pin chỉ tính lúc ghi bước).
Belief state = frozenset các state vật lý.
"""

from backend.core.grid import DIRECTIONS

RESCUE = "rescue"
# Cùng thứ tự với DIRECTIONS: lên, xuống, phải, trái
MOVES = dict(zip(["up", "down", "right", "left"], DIRECTIONS))
ACTIONS = [RESCUE, *MOVES]
ACTION_NAMES = {
    "rescue": "Cứu",
    "up": "Lên",
    "down": "Xuống",
    "right": "Phải",
    "left": "Trái",
}
def next_position(grid, robot, pos, action):
    """Ô đến sau khi đi theo hướng `action`; đụng tường thì đứng yên."""
    d_row, d_col = MOVES[action]
    target = (pos[0] + d_row, pos[1] + d_col)
    if grid.can_enter(target, robot.can_enter_hazard):
        return target
    return pos


class BeliefProblem:
    """Cùng giao diện với Problem, để dùng lại breadth_first_search."""
    def __init__(self, grid, robot, initial_belief):
        self.grid = grid
        self.robot = robot
        self.initial_state = initial_belief

    def is_goal(self, belief):
        return all(len(victims) == 0 for _, victims in belief)

    def actions(self, belief):
        return ACTIONS

    def result(self, belief, action):
        return frozenset(self._apply(state, action) for state in belief)

    def step_cost(self, belief, action):
        return 1

    def _apply(self, state, action):
        pos, victims = state
        if action == RESCUE:
            return (pos, victims - {pos})
        return (next_position(self.grid, self.robot, pos, action), victims)


def ibs_partially_observable(grid, robot):
    """Robot biết loại ô mình đang đứng: mọi ô cùng loại với ô xuất phát."""
    cell_type = grid.get(robot.start)
    victims = frozenset(grid.victims())
    return frozenset(
        ((r, c), victims)
        for r in range(grid.rows)
        for c in range(grid.cols)
        if grid.get((r, c)) == cell_type
    )


def ibs_no_observation(grid, robot):
    """Robot không biết gì: mọi ô đi vào được, cộng thêm ô xuất phát."""
    victims = frozenset(grid.victims())
    cells = {
        (r, c)
        for r in range(grid.rows)
        for c in range(grid.cols)
        if grid.can_enter((r, c), robot.can_enter_hazard)
    }
    cells.add(tuple(robot.start))
    return frozenset((pos, victims) for pos in cells)


def plan_of(goal_node):
    """Lần ngược parent để lấy chuỗi action."""
    plan = []
    node = goal_node
    while node.parent is not None:
        plan.append(node.action)
        node = node.parent
    plan.reverse()
    return plan


def format_output(problem, plan):
    """Văn bản cho bảng "Chi tiết thực thi"."""
    belief = problem.initial_state
    lines = [f"Belief ban đầu: {len(belief)} trạng thái"]
    if not plan:
        lines.append("Không cần hành động nào.")
        return "\n".join(lines)

    names = ", ".join(ACTION_NAMES[action] for action in plan)
    lines.append(f"Kế hoạch (đúng với mọi vị trí xuất phát có thể): {names}")
    for i, action in enumerate(plan, start=1):
        belief = problem.result(belief, action)
        lines.append(
            f"{i}. {ACTION_NAMES[action]} → belief còn {len(belief)} trạng thái"
        )
    return "\n".join(lines)


def execute(grid, robot, plan, recorder):
    """Đi theo `plan` từ vị trí thật. Trả True nếu cứu được hết nạn nhân."""
    pos = tuple(robot.start)
    battery = robot.battery
    victims = set(grid.victims())
    for action in plan:
        if action == RESCUE:
            if pos in victims:
                victims.remove(pos)
                recorder.rescue(robot.id, pos)
            continue
        target = next_position(grid, robot, pos, action)
        if target == pos:
            continue  # đụng tường: không ghi bước
        if grid.cost(target) > battery:
            return False  # hết pin, dừng tại chỗ
        battery -= grid.cost(target)
        pos = target
        recorder.move(robot.id, pos, battery)
    return not victims
