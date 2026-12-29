import itertools

from backend.algorithms.base import Algorithm
from backend.algorithms.node import Node, child_node, record_path
from backend.algorithms.problem import Problem

CUTOFF = "cutoff"  # chạm giới hạn độ sâu; failure được biểu diễn bằng None


def iterative_deepening_search(problem):
    for depth in itertools.count():  # depth = 0 to ∞
        result = depth_limited_search(problem, depth)
        if result != CUTOFF:
            return result


def depth_limited_search(problem, limit):
    return recursive_dls(Node(problem.initial_state), problem, limit)


def recursive_dls(node, problem, limit):
    if problem.is_goal(node.state):
        return node  # solution(node)
    elif limit == 0:
        return CUTOFF
    else:
        cutoff_occurred = False
        for action in problem.actions(node.state):
            child = child_node(problem, node, action)
            # BỔ SUNG ngoài mã giả: bỏ qua child lặp lại trên nhánh đang đi, để tránh treo
            if is_on_path(child, node):
                continue
            result = recursive_dls(child, problem, limit - 1)
            if result == CUTOFF:
                cutoff_occurred = True
            elif result is not None:  # result ≠ failure
                return result
        if cutoff_occurred:
            return CUTOFF
        else:
            return None  # failure


def is_on_path(child, node):
    """Đã có node cùng (vị trí, nạn nhân còn lại) trên đường từ gốc đến `node` chưa.

    Không so pin: quay lại chỗ cũ mà chưa cứu thêm ai thì chỉ tốn thêm pin.
    """
    key = child.state[:2]
    while node is not None:
        if node.state[:2] == key:
            return True
        node = node.parent
    return False


class IterativeDeepeningSearch(Algorithm):
    id = "ids"
    name = "Iterative Deepening Search"
    group = "uninformed"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = Problem(grid, robot)
        goal = iterative_deepening_search(problem)
        if goal is None:
            return False  # failure: không ghi bước nào
        record_path(goal, robot.id, recorder)
        return True
