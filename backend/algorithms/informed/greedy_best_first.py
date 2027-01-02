from backend.algorithms.base import Algorithm
from backend.algorithms.node import Node, PriorityFrontier, child_node, record_path
from backend.algorithms.problem import Problem


def greedy_best_first_search(problem):
    """GBFS theo các bước B1-B9. Trả về node đích, hoặc None nếu failure."""
    def h(node):
        return problem.heuristic(node.state)

    node = Node(problem.initial_state)  # B1
    frontier = PriorityFrontier()  # B2: xếp theo h tăng dần
    frontier.add(node, h(node))
    explored = set()
    while len(frontier) > 0:  # B3, B9
        node = frontier.pop()  # B4: h nhỏ nhất
        if problem.is_goal(node.state):  # B5
            return node  # solution(node)
        explored.add(node.state)  # B6
        for action in problem.actions(node.state):  # B7
            child = child_node(problem, node, action)
            # B8 (child đã trong explored thì bỏ qua)
            if child.state not in frontier and child.state not in explored:
                frontier.add(child, h(child))
            elif child.state in frontier and h(child) < frontier.priority_of(
                child.state
            ):
                frontier.add(child, h(child))  # thay node cũ
    return None  # B3: failure


class GreedyBestFirstSearch(Algorithm):
    id = "greedy_best_first"
    name = "Greedy Best-First Search"
    group = "informed"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = Problem(grid, robot)
        goal = greedy_best_first_search(problem)
        if goal is None:
            return False  # failure: không ghi bước nào
        record_path(goal, robot.id, recorder)
        return True
