import math

from backend.algorithms.base import Algorithm
from backend.algorithms.node import Node, child_node, record_path
from backend.algorithms.problem import Problem


def rbfs_search(problem):
    root = Node(problem.initial_state)  # B1
    root.f = problem.heuristic(root.state)
    result, _ = rbfs(problem, root, math.inf)  # B2: f_limit = ∞
    return result


def rbfs(problem, node, f_limit):
    if problem.is_goal(node.state):  # B3
        return node, f_limit  # solution(node)

    # B4: sinh các nút kế tiếp
    children = [
        child_node(problem, node, action) for action in problem.actions(node.state)
    ]
    if not children:
        return None, math.inf  # failure

    # B5: f[child] = max(f(child), f(hiện tại))
    for child in children:
        child.f = max(child.path_cost + problem.heuristic(child.state), node.f)

    while True:  # B11
        # B6: chọn nút có f nhỏ nhất (bằng nhau thì lấy nút sinh ra trước)
        best = min(children, key=lambda c: c.f)
        # B7 (+ BỔ SUNG ngoài các bước: best.f == math.inf để tránh lặp vô hạn
        # khi mọi nhánh con đều bế tắc và f_limit = ∞)
        if best.f > f_limit or best.f == math.inf:
            return None, best.f
        # B8: f nhỏ thứ hai trong các nút con (∞ nếu chỉ có 1 nút con)
        alt = min((c.f for c in children if c is not best), default=math.inf)
        # B9: gọi đệ quy với giới hạn mới min(f_limit, alt)
        result, best.f = rbfs(problem, best, min(f_limit, alt))
        if result is not None:  # B10: tìm thấy solution
            return result, best.f


class RecursiveBestFirstSearch(Algorithm):
    id = "rbfs"
    name = "Recursive Best-First Search"
    group = "informed"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = Problem(grid, robot)
        goal = rbfs_search(problem)
        if goal is None:
            return False  # failure: không ghi bước nào
        record_path(goal, robot.id, recorder)
        return True
