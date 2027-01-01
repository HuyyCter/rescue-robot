"""Expectimax: robot chọn giá trị lớn nhất, hiểm họa đi ngẫu nhiên đều."""

import random

from backend.algorithms.adversarial.game import Game
from backend.algorithms.base import Algorithm

SEED = 42


def expectimax(game, state, depth):
    """depth = số vòng còn nhìn trước (giảm sau mỗi lượt của hiểm họa)."""
    if depth == 0 or game.is_terminal(state):
        return game.evaluate(state)
    chance = game.is_hazard_turn(state)
    next_depth = depth - 1 if chance else depth
    values = [
        expectimax(game, game.result(state, a), next_depth)
        for a in game.actions(state)
    ]
    if chance:
        return sum(values) / len(values)  # nút may rủi: giá trị kỳ vọng
    return max(values)  # nút MAX


def best_action(game, state, depth):
    """Hòa điểm thì lấy action đứng trước (đứng yên xếp cuối)."""
    return max(
        game.actions(state),
        key=lambda a: expectimax(game, game.result(state, a), depth),
    )


class Expectimax(Algorithm):
    id = "expectimax"
    name = "Expectimax"
    group = "adversarial"

    def run(self, grid, robots, hazard, recorder):
        if hazard is None:
            return False
        game = Game(grid, robots, hazard)
        # Nhiều robot thì nhánh tăng rất nhanh nên nhìn trước ít hơn
        depth = {1: 3, 2: 2}.get(len(robots), 1)
        rng = random.Random(SEED)  # nước đi thật của hiểm họa
        state = game.initial_state()
        for robot in robots:
            if tuple(robot.start) in grid.victims() and tuple(robot.start) != hazard:
                recorder.rescue(robot.id, robot.start)

        while not game.is_terminal(state):
            if game.is_hazard_turn(state):
                target = rng.choice(game.actions(state))
                if target != state.hazard:
                    recorder.hazard_move(target)
                state = game.result(state, target)
                continue
            i = state.turn
            action = best_action(game, state, depth)
            new_state = game.result(state, action)
            if action is not None and action != state.positions[i]:
                recorder.move(robots[i].id, action, new_state.batteries[i])
                if new_state.positions[i] is not None and action in state.victims:
                    recorder.rescue(robots[i].id, action)
            state = new_state

        caught = [r.id for r, p in zip(robots, state.positions) if p is None]
        recorder.set_output(
            f"Số vòng: {state.rounds}\n"
            f"Nạn nhân còn lại: {len(state.victims)}\n"
            f"Robot bị hiểm họa bắt: {', '.join(caught) or 'không'}"
        )
        return not state.victims
