import itertools
import math
import random

from backend.algorithms.base import Algorithm
from backend.algorithms.local.tour import SEED, TourProblem

T0 = 20  # nhiệt độ ban đầu
STEPS = 200  # số vòng đến khi T = 0


def schedule(t):
    """Giảm tuyến tính, bằng đúng 0 tại t = STEPS."""
    return max(0, T0 * (1 - t / STEPS))


def simulated_annealing(problem, schedule, rng):
    current = problem.initial_state()
    # BỔ SUNG ngoài mã giả: dưới 2 nạn nhân thì không có successor để chọn
    if len(current) < 2:
        return current
    for t in itertools.count(1):  # t = 1 to infinity
        T = schedule(t)
        if T == 0:
            return current
        next_state = problem.random_successor(current, rng)
        delta = problem.value(next_state) - problem.value(current)
        if delta > 0:  # noqa: SIM114
            current = next_state
        elif rng.random() < math.exp(delta / T):
            current = next_state


class SimulatedAnnealing(Algorithm):
    id = "simulated_annealing"
    name = "Simulated Annealing"
    group = "local"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = TourProblem(grid, robot)
        state = simulated_annealing(problem, schedule, random.Random(SEED))
        return problem.record(state, robot.id, recorder)
