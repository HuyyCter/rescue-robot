from collections import deque

from backend.algorithms.base import Algorithm
from backend.algorithms.node import Node, child_node, record_path
from backend.algorithms.problem import Problem


def breadth_first_search(problem):
    """BFS đúng mã giả. Trả về node đích, hoặc None nếu failure.
    Nhóm Complex Environment cũng dùng lại hàm này (xem complex_env/belief.py).
    """
    node = Node(problem.initial_state)
    if problem.is_goal(node.state):
        return node  # solution(node)
    frontier = deque([node])  # FIFO
    frontier_states = {node.state}  # để kiểm tra "child not in frontier"
    explored = set()
    while frontier:
        node = frontier.popleft()
        frontier_states.remove(node.state)
        explored.add(node.state)
        for action in problem.actions(node.state):
            child = child_node(problem, node, action)
            if child.state not in explored and child.state not in frontier_states:
                if problem.is_goal(child.state):  # kiểm tra đích ngay khi sinh
                    return child
                frontier.append(child)
                frontier_states.add(child.state)
    return None  # failure


class BreadthFirstSearch(Algorithm):
    id = "bfs"
    name = "Breadth-first search"
    group = "uninformed"
    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = Problem(grid, robot)
        goal = breadth_first_search(problem)
        if goal is None:
            return False  # failure: không ghi bước nào
        record_path(goal, robot.id, recorder)
        return True
