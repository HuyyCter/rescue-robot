from backend.algorithms.base import Algorithm
from backend.algorithms.node import Node, child_node, record_path
from backend.algorithms.problem import Problem


def depth_first_search(problem):
    """DFS trên đồ thị (có explored). Trả về node đích, hoặc None nếu failure."""
    node = Node(problem.initial_state)
    if problem.is_goal(node.state):
        return node
    frontier = [node]  # LIFO (ngăn xếp)
    frontier_states = {node.state}
    explored = set()
    while frontier:
        node = frontier.pop()
        frontier_states.remove(node.state)
        explored.add(node.state)
        # Đẩy ngược để action đứng trước (cứu, lên, xuống...) được xét trước
        for action in reversed(problem.actions(node.state)):
            child = child_node(problem, node, action)
            if child.state not in explored and child.state not in frontier_states:
                if problem.is_goal(child.state):
                    return child
                frontier.append(child)
                frontier_states.add(child.state)
    return None  # failure


class DepthFirstSearch(Algorithm):
    id = "dfs"
    name = "Depth-first search"
    group = "uninformed"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = Problem(grid, robot)
        goal = depth_first_search(problem)
        if goal is None:
            return False  # failure: không ghi bước nào
        record_path(goal, robot.id, recorder)
        return True
