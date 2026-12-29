from backend.algorithms.base import Algorithm
from backend.algorithms.node import Node, PriorityFrontier, child_node, record_path
from backend.algorithms.problem import Problem


def a_star_search(problem):

    def f(node):
        return node.path_cost + problem.heuristic(node.state)

    node = Node(problem.initial_state)  # B1
    frontier = PriorityFrontier()  # B2: xếp theo f tăng dần
    frontier.add(node, f(node))
    explored = set()
    while len(frontier) > 0:  # B3, B9
        node = frontier.pop()  # B4: f nhỏ nhất
        if problem.is_goal(node.state):  # B5
            return node  # solution(node)
        explored.add(node.state)  # B6
        for action in problem.actions(node.state):  # B7
            child = child_node(problem, node, action)
            # B8
            if child.state not in frontier and child.state not in explored:
                frontier.add(child, f(child))
            elif child.state in frontier and f(child) < frontier.priority_of(
                child.state
            ):
                frontier.add(child, f(child))  # thay node cũ
    return None  # B3: failure


class AStarSearch(Algorithm):
    id = "a_star"
    name = "A* Search"
    group = "informed"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = Problem(grid, robot)
        goal = a_star_search(problem)
        if goal is None:
            return False  # failure: không ghi bước nào
        record_path(goal, robot.id, recorder)
        return True
