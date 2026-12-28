class Recorder:
    def __init__(self):
        self.steps = []
        self.fog = False  # True: bản đồ bắt đầu bị sương mù (Complex Environment)
        self.output = (
            None  # văn bản cho bảng "Chi tiết thực thi", None thì frontend tự sinh
        )

    def move(self, robot_id, pos, battery):
        self.steps.append(
            {"type": "move", "robot_id": robot_id, "to": list(pos), "battery": battery}
        )

    def rescue(self, robot_id, pos):
        self.steps.append({"type": "rescue", "robot_id": robot_id, "at": list(pos)})

    def reveal(self, robot_id, cells):
        self.steps.append(
            {"type": "reveal", "robot_id": robot_id, "cells": [list(c) for c in cells]}
        )

    def hazard_move(self, pos):
        self.steps.append({"type": "hazard_move", "to": list(pos)})

    def set_fog(self):
        self.fog = True

    def set_output(self, text):
        self.output = text
