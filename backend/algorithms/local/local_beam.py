import math
import random

from backend.algorithms.base import Algorithm
from backend.algorithms.local.tour import SEED, TourProblem

K = 3  # độ rộng chùm


def local_beam_search(problem, k, rng):
    """Trả về thứ tự đủ pin, hoặc None nếu failure."""
    # k = min(k, n!): không thể có nhiều hơn n! hoán vị khác nhau
    k = min(k, math.factorial(len(problem.victims)))
    states = []
    while len(states) < k:  # k randomly generated states
        state = problem.random_state(rng)
        if state not in states:
            states.append(state)

    while True:
        for state in states:
            if problem.is_goal(state):
                return state
        # BỔ SUNG ngoài mã giả: bỏ successor trùng (dict giữ thứ tự sinh ra)
        successors = list(
            dict.fromkeys(s for state in states for s in problem.successors(state))
        )
        if not successors:
            return None  # failure
        best_before = max(problem.value(s) for s in states)
        # k best states (sorted ổn định: hòa thì giữ thứ tự sinh ra)
        states = sorted(successors, key=problem.value, reverse=True)[:k]
        # BỔ SUNG ngoài mã giả: không cải thiện thì dừng, tránh lặp vô hạn
        if problem.value(states[0]) <= best_before:
            return None


class LocalBeam(Algorithm):
    id = "local_beam"
    name = "Local beam search"
    group = "local"

    def run(self, grid, robots, hazard, recorder):
        robot = robots[0]
        problem = TourProblem(grid, robot)
        if not problem.victims:
            return True
        state = local_beam_search(problem, K, random.Random(SEED))
        if state is None:
            return False  # failure: không ghi bước nào
        return problem.record(state, robot.id, recorder)
