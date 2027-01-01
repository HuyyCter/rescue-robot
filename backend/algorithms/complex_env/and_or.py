from backend.algorithms.base import Algorithm
from backend.algorithms.problem import Problem


class SlipProblem(Problem):
    """Đi vào ô H có thể bị trượt thêm 1 ô cùng hướng."""

    def results(self, state, action):
        """RESULTS trong mã giả: danh sách state có thể xảy ra, thứ tự [dừng, trượt]."""
        stop = self.result(state, action)
        outcomes = [stop]
        kind, target = action
        if kind == "move" and self.grid.get(target) == "H":
            pos = state[0]
            beyond = (2 * target[0] - pos[0], 2 * target[1] - pos[1])
            if self.grid.can_enter(beyond, self.robot.can_enter_hazard):
                _, victims, battery = stop
                cost = self.grid.cost(beyond)
                if cost <= battery:
                    outcomes.append((beyond, victims, battery - cost))
        return outcomes


def and_or_search(problem):
    return or_search(problem.initial_state, problem, [])


def or_search(state, problem, path):
    if problem.is_goal(state):
        return []  # empty_plan
    # LỆCH mã giả (`state in path`): so (vị trí, nạn nhân còn lại), bỏ qua pin.
    # Pin giảm sau mỗi bước nên so cả state thì không bao giờ trùng.
    if any(state[:2] == old[:2] for old in path):
        return None  # failure
    for action in problem.actions(state):
        plan = and_search(problem.results(state, action), problem, path + [state])
        if plan is not None:
            return [action, plan]
    return None


def and_search(states, problem, path):
    conditional_plan = {}
    for state in states:
        plan = or_search(state, problem, path)
        if plan is None:
            return None
        conditional_plan[state] = plan
    return conditional_plan


def format_plan(plan, robot_id, indent=""):
    """Đổi kế hoạch có điều kiện thành văn bản cho bảng "Chi tiết thực thi"."""
    lines = []
    while plan:
        (kind, pos), and_plan = plan
        if kind == "move":
            lines.append(f"{indent}{robot_id}: đi tới {pos}")
        else:
            lines.append(f"{indent}{robot_id}: cứu nạn nhân tại {pos}")
        if len(and_plan) == 1:
            plan = next(iter(and_plan.values()))
            continue
        for state, sub_plan in and_plan.items():
            lines.append(f"{indent}nếu robot ở {state[0]}, pin {state[2]}:")
            lines.extend(format_plan(sub_plan, robot_id, indent + "  "))
        break
    return lines


def record_scenario(problem, plan, robot_id, recorder):
    """Phát lại 1 kịch bản: luôn trượt khi có thể."""
    state = problem.initial_state
    while plan:
        action, and_plan = plan
        stop = problem.result(state, action)
        new_state = problem.results(state, action)[-1]
        kind, target = action
        if kind == "rescue":
            recorder.rescue(robot_id, target)
        else:
            recorder.move(robot_id, target, stop[2])
            if new_state != stop:  # trượt thêm 1 ô
                recorder.move(robot_id, new_state[0], new_state[2])
        plan = and_plan[new_state]
        state = new_state


class AndOrSearch(Algorithm):
    id = "and_or"
    name = "AND-OR Search"
    group = "complex_env"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = SlipProblem(grid, robot)
        plan = and_or_search(problem)
        if plan is None:
            return False  # failure: không ghi bước nào
        text = "\n".join(format_plan(plan, robot.id))
        recorder.set_output(text or "Không có nạn nhân nào, không cần hành động.")
        record_scenario(problem, plan, robot.id, recorder)
        return True
