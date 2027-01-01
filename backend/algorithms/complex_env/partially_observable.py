from backend.algorithms.base import Algorithm
from backend.algorithms.complex_env.belief import (
    BeliefProblem,
    execute,
    format_output,
    ibs_partially_observable,
    plan_of,
)
from backend.algorithms.uninformed.bfs import breadth_first_search


class PartiallyObservable(Algorithm):
    id = "partially_observable"
    name = "Partially observable (belief state)"
    group = "complex_env"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        recorder.set_fog()
        problem = BeliefProblem(grid, robot, ibs_partially_observable(grid, robot))
        goal = breadth_first_search(problem)  # BFS y như cũ
        if goal is None:
            return False  # failure: không ghi bước nào
        plan = plan_of(goal)
        recorder.set_output(format_output(problem, plan))
        recorder.reveal(robot.id, [robot.start])  # quan sát ban đầu
        return execute(grid, robot, plan, recorder)
