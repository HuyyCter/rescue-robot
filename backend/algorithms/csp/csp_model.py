"""Mô hình dùng chung cho nhóm CSP: biến = nạn nhân, giá trị = id robot."""

import itertools

from backend.algorithms.local.tour import TourProblem


class RescueCSP:
    def __init__(self, grid, robots):
        self.variables = grid.victims()  # thứ tự quét hàng
        self.robots = {r.id: r for r in robots}
        self.tours = {r.id: TourProblem(grid, r) for r in robots}
        # Chỉ giữ robot một mình đến được nạn nhân: có đường và đủ pin
        self.domains = {
            v: [rid for rid in self.robots if self.is_consistent(v, rid, {})]
            for v in self.variables
        }

    def best_order(self, robot_id, victims):
        """Trả (thứ tự ghé rẻ nhất, tổng pin) của robot cho nhóm nạn nhân."""
        tour = self.tours[robot_id]
        order = min(itertools.permutations(victims), key=tour.total)
        return order, tour.total(order)

    def is_consistent(self, var, value, assignment):
        """Robot `value` có đủ pin nếu nhận thêm nạn nhân `var` không."""
        group = [v for v, rid in assignment.items() if rid == value] + [var]
        return self.best_order(value, group)[1] <= self.robots[value].battery
