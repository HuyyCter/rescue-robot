"""Trò chơi robot - hiểm họa, dùng chung cho nhóm Adversarial. (ĐỀ XUẤT, chờ nhóm duyệt)

Luật:
- Lượt đi: R1, R2..., rồi đến hiểm họa. Hết một vòng thì rounds + 1.
- Mỗi lượt: đi sang 1 ô kề hoặc đứng yên.
- Hiểm họa chỉ được đi 2 vòng 1 lần (vòng thứ 2, 4, 6...).
- Hiểm họa không được đi vào hay đứng lại trên ô còn nạn nhân.
- Robot vào ô có nạn nhân thì cứu luôn.
- Robot và hiểm họa trùng ô thì robot bị loại. Hiểm họa không qua được ô O.
"""

import heapq
from typing import NamedTuple

MAX_ROUNDS = 50  # chặn vòng lặp vô hạn khi robot cứ đứng yên
HAZARD_EVERY = 2  # hiểm họa đi 1 lần sau mỗi HAZARD_EVERY vòng
RESCUE_SCORE = 1000
CAUGHT_SCORE = -1000
UNREACHABLE = 200


class State(NamedTuple):
    positions: tuple  # vị trí từng robot, None nếu đã bị loại
    batteries: tuple
    victims: frozenset
    hazard: tuple
    turn: int  # 0..n-1: robot, n: hiểm họa
    rounds: int
    score: int


class Game:
    def __init__(self, grid, robots, hazard):
        self.grid = grid
        self.robots = robots
        self.hazard_start = tuple(hazard)
        # distances[i][victim][ô]: pin rẻ nhất để robot i đi từ ô đó đến victim
        self.distances = [
            {v: self._distances(v, r.can_enter_hazard) for v in grid.victims()}
            for r in robots
        ]

    def _distances(self, victim, can_enter_hazard):
        """Dijkstra ngược từ nạn nhân."""
        cost = {victim: 0}
        frontier = [(0, victim)]
        while frontier:
            current, pos = heapq.heappop(frontier)
            if current > cost[pos]:
                continue
            for nxt in self.grid.neighbors(pos, can_enter_hazard):
                new_cost = current + self.grid.cost(pos)  # đi từ nxt vào pos
                if new_cost < cost.get(nxt, UNREACHABLE):
                    cost[nxt] = new_cost
                    heapq.heappush(frontier, (new_cost, nxt))
        return cost

    def initial_state(self):
        positions = []
        victims = set(self.grid.victims())
        score = 0
        for robot in self.robots:
            pos = tuple(robot.start)
            if pos == self.hazard_start:
                positions.append(None)
                score += CAUGHT_SCORE
                continue
            positions.append(pos)
            if pos in victims:  # xuất phát trên nạn nhân
                victims.remove(pos)
                score += RESCUE_SCORE
        batteries = tuple(r.battery for r in self.robots)
        return State(
            tuple(positions),
            batteries,
            frozenset(victims),
            self.hazard_start,
            0,
            0,
            score,
        )

    def is_hazard_turn(self, state):
        return state.turn == len(self.robots)

    def is_terminal(self, state):
        if not state.victims or state.rounds >= MAX_ROUNDS:
            return True
        # Không còn robot nào sống và đủ pin để đi tiếp
        return not any(
            pos is not None
            and any(
                self.grid.cost(n) <= battery
                for n in self.grid.neighbors(pos, robot.can_enter_hazard)
            )
            for robot, pos, battery in zip(
                self.robots, state.positions, state.batteries
            )
        )

    def actions(self, state):
        """Action là ô sẽ đến (bằng ô hiện tại nghĩa là đứng yên)."""
        if self.is_hazard_turn(state):
            if state.rounds % HAZARD_EVERY != HAZARD_EVERY - 1:
                return [state.hazard]  # vòng này hiểm họa chưa được đi
            moves = [*self.grid.neighbors(state.hazard), state.hazard]
            # Không chiếm ô còn nạn nhân; kẹt không còn ô nào thì đứng yên
            return [m for m in moves if m not in state.victims] or [state.hazard]
        pos = state.positions[state.turn]
        if pos is None:
            return [None]
        battery = state.batteries[state.turn]
        can_enter_hazard = self.robots[state.turn].can_enter_hazard
        moves = [
            n
            for n in self.grid.neighbors(pos, can_enter_hazard)
            if self.grid.cost(n) <= battery
        ]
        return [*moves, pos]

    def result(self, state, action):
        positions = list(state.positions)
        if self.is_hazard_turn(state):
            caught = sum(p == action for p in positions)
            return state._replace(
                positions=tuple(None if p == action else p for p in positions),
                hazard=action,
                turn=0,
                rounds=state.rounds + 1,
                score=state.score + caught * CAUGHT_SCORE,
            )

        i = state.turn
        if action is None or action == positions[i]:
            return state._replace(turn=i + 1)
        batteries = list(state.batteries)
        batteries[i] -= self.grid.cost(action)
        victims, score = state.victims, state.score
        if action == state.hazard:
            positions[i] = None
            score += CAUGHT_SCORE
        else:
            positions[i] = action
            if action in victims:
                victims = victims - {action}
                score += RESCUE_SCORE - state.rounds  # cứu sớm được điểm hơn
        return State(
            tuple(positions),
            tuple(batteries),
            victims,
            state.hazard,
            i + 1,
            state.rounds,
            score,
        )

    def evaluate(self, state):
        """Điểm đã có, trừ khoảng cách mỗi robot đến nạn nhân gần nhất.

        Nạn nhân xa hơn số pin còn lại được tính là không đến được.
        """
        value = state.score
        if state.victims:
            for i, pos in enumerate(state.positions):
                if pos is not None:
                    nearest = min(
                        self.distances[i][v].get(pos, UNREACHABLE)
                        for v in state.victims
                    )
                    value -= nearest if nearest <= state.batteries[i] else UNREACHABLE
        return value
