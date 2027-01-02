"""Minimax: đội robot là MAX, hiểm họa là MIN."""

import math

from backend.algorithms.adversarial.game import Game
from backend.algorithms.base import Algorithm


def minimax_search(game, state, depth):
    """Trả về action tốt nhất cho bên đang đến lượt."""
    # Mã giả chỉ gọi MAX-VALUE; ở đây dùng thêm MIN-VALUE cho nước đi của hiểm họa
    _, move = value_of(game, state, depth)
    return move


def value_of(game, state, depth):
    """Chọn MIN-VALUE hay MAX-VALUE theo lượt đi (TO-MOVE)."""
    if game.is_hazard_turn(state):
        return min_value(game, state, depth)
    # LỆCH mã giả: nhiều robot thì MAX gọi tiếp MAX
    return max_value(game, state, depth)


def max_value(game, state, depth):
    # LỆCH mã giả: thêm giới hạn độ sâu (depth == 0)
    if depth == 0 or game.is_terminal(state):
        return game.evaluate(state), None  # UTILITY
    v, move = -math.inf, None
    for a in game.actions(state):
        v2, _ = value_of(game, game.result(state, a), depth)
        if v2 > v:
            v, move = v2, a
    return v, move


def min_value(game, state, depth):
    if depth == 0 or game.is_terminal(state):
        return game.evaluate(state), None  # UTILITY
    v, move = math.inf, None
    for a in game.actions(state):
        # Hiểm họa đi xong là hết 1 vòng
        v2, _ = value_of(game, game.result(state, a), depth - 1)
        if v2 < v:
            v, move = v2, a
    return v, move


class Minimax(Algorithm):
    id = "minimax"
    name = "Minimax"
    group = "adversarial"

    def run(self, grid, robots, hazard, recorder):
        if hazard is None:
            return False
        game = Game(grid, robots, hazard)
        # Số vòng nhìn trước; nhiều robot thì nhánh tăng rất nhanh
        depth = {1: 3, 2: 2}.get(len(robots), 1)
        state = game.initial_state()
        for robot in robots:
            if tuple(robot.start) in grid.victims() and tuple(robot.start) != hazard:
                recorder.rescue(robot.id, robot.start)

        while not game.is_terminal(state):
            actions = game.actions(state)
            # Chỉ có 1 lựa chọn thì khỏi tìm
            action = (
                actions[0] if len(actions) == 1 else minimax_search(game, state, depth)
            )
            new_state = game.result(state, action)
            if game.is_hazard_turn(state):
                if action != state.hazard:
                    recorder.hazard_move(action)
            else:
                i = state.turn
                if action is not None and action != state.positions[i]:
                    recorder.move(robots[i].id, action, new_state.batteries[i])
                    if new_state.positions[i] is not None and action in state.victims:
                        recorder.rescue(robots[i].id, action)
            state = new_state

        return not state.victims
