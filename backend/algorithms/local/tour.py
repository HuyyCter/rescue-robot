"""Mô hình dùng chung cho Local Search: state là thứ tự cứu các nạn nhân."""

import heapq
import itertools

SEED = 42  # cố định để cùng bản đồ luôn ra cùng kết quả
UNREACHABLE = 10**6  # chi phí thay cho đoạn không có đường đi


class TourProblem:
    def __init__(self, grid, robot):
        self.grid = grid
        self.robot = robot
        self.start = tuple(robot.start)
        self.victims = grid.victims()
        # (a, b) -> (chi phí, đường đi không gồm a), chỉ có cặp đi tới được
        self._legs = {}
        for source in [self.start, *self.victims]:
            self._find_legs(source)

    def _find_legs(self, source):
        """Dijkstra từ `source`, lưu đường rẻ nhất đến từng nạn nhân."""
        cost = {source: 0}
        path = {source: []}
        frontier = [(0, source)]
        while frontier:
            current_cost, pos = heapq.heappop(frontier)
            if current_cost > cost[pos]:
                continue
            for nxt in self.grid.neighbors(pos, self.robot.can_enter_hazard):
                new_cost = current_cost + self.grid.cost(nxt)
                if nxt not in cost or new_cost < cost[nxt]:
                    cost[nxt] = new_cost
                    path[nxt] = [*path[pos], nxt]
                    heapq.heappush(frontier, (new_cost, nxt))
        for victim in self.victims:
            if victim in cost:
                self._legs[source, victim] = (cost[victim], path[victim])

    def initial_state(self):
        """Thứ tự quét theo hàng, trái sang phải."""
        return tuple(self.victims)

    def random_state(self, rng):
        return tuple(rng.sample(self.victims, len(self.victims)))

    def successors(self, state):
        """Mọi cách đổi chỗ 2 nạn nhân, theo thứ tự cặp (i, j) với i < j."""
        result = []
        for i, j in itertools.combinations(range(len(state)), 2):
            order = list(state)
            order[i], order[j] = order[j], order[i]
            result.append(tuple(order))
        return result

    def random_successor(self, state, rng):
        return rng.choice(self.successors(state))

    def total(self, state):
        """Tổng pin để đi từ start qua các nạn nhân theo thứ tự `state`."""
        result = 0
        pos = self.start
        for victim in state:
            leg = self._legs.get((pos, victim))
            result += leg[0] if leg else UNREACHABLE
            pos = victim
        return result

    def value(self, state):
        return -self.total(state)

    def is_goal(self, state):
        """Đủ pin để cứu hết (chỉ Local Beam dùng)."""
        return self.total(state) <= self.robot.battery

    def record(self, state, robot_id, recorder):
        """Cho robot đi theo thứ tự `state`. Trả True nếu cứu được hết."""
        pos = self.start
        battery = self.robot.battery
        for victim in state:
            leg = self._legs.get((pos, victim))
            if leg is None:
                return False  # không có đường
            for cell in leg[1]:
                if self.grid.cost(cell) > battery:
                    return False  # hết pin, dừng tại chỗ
                battery -= self.grid.cost(cell)
                recorder.move(robot_id, cell, battery)
            recorder.rescue(robot_id, victim)
            pos = victim
        return True
