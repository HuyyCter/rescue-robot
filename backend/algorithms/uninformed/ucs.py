from backend.algorithms.base import Algorithm
from backend.algorithms.node import Node, PriorityFrontier, child_node, record_path
from backend.algorithms.problem import Problem


def uniform_cost_search(problem):
    node = Node(problem.initial_state)  # PATH_COST = 0
    frontier = PriorityFrontier()  # xếp theo path_cost tăng dần
    frontier.add(node, node.path_cost)
    explored = set()
    while len(frontier) > 0:
        node = frontier.pop()  # path_cost nhỏ nhất
        if problem.is_goal(node.state):
            return node  # solution(node)
        explored.add(node.state)
        for action in problem.actions(node.state):
            child = child_node(problem, node, action)
            if child.state not in explored and child.state not in frontier:
                frontier.add(child, child.path_cost)
            elif child.state in frontier and child.path_cost < frontier.priority_of(
                child.state
            ):
                frontier.add(child, child.path_cost)
    return None  # failure


class UniformCostSearch(Algorithm):
    id = "ucs"
    name = "Uniform Cost Search"
    group = "uninformed"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = Problem(grid, robot)
        goal = uniform_cost_search(problem)
        if goal is None:
            return False  # failure: không ghi bước nào
        record_path(goal, robot.id, recorder)
        return True
