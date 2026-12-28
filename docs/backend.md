File này chứa nội dung code của các file trong folder backend

- run.py:
```
from backend.app import create_app

if __name__ == "__main__":
    create_app().run(debug=True)

```

- base.py:
```
class Algorithm:
    id = ""
    name = ""
    group = ""

    def run(self, grid, robots, hazard, recorder) -> bool:
        """Trả True nếu cứu được hết nạn nhân, False nếu không."""
        raise NotImplementedError

```

- node.py:
```
import heapq
import itertools


class Node:
    def __init__(self, state, parent=None, action=None, step_cost=0):
        self.state = state
        self.parent = parent
        self.action = action  # ("move", pos) hoặc ("rescue", pos)
        self.depth = parent.depth + 1 if parent else 0  # cho DLS, IDS
        self.path_cost = parent.path_cost + step_cost if parent else 0  # cho UCS, A*


def child_node(problem, node, action):
    """Dựng node con sau khi làm `action` tại `node` (hàm child_node trong mã giả)."""
    return Node(
        state=problem.result(node.state, action),
        parent=node,
        action=action,
        step_cost=problem.step_cost(node.state, action),
    )


def record_path(goal_node, robot_id, recorder):
    """Truy ngược từ node đích về gốc, rồi ghi các hành động theo đúng thứ tự.

    Pin sau mỗi bước `move` lấy từ state của node (state = (pos, victims, battery)).
    """
    nodes = []
    node = goal_node
    while node.parent is not None:
        nodes.append(node)
        node = node.parent
    for node in reversed(nodes):
        kind, pos = node.action
        if kind == "move":
            recorder.move(robot_id, pos, node.state[2])
        else:
            recorder.rescue(robot_id, pos)


class PriorityFrontier:
    """Hàng đợi ưu tiên cho UCS, Greedy, A*: có tra cứu theo state và thay thế node.

    Priority nhỏ nhất ra trước; bằng nhau thì node vào trước ra trước.
    """

    def __init__(self):
        self._heap = []  # (priority, thứ tự vào, state)
        self._entries = {}  # state -> (node, priority, thứ tự vào): bản đang sống
        self._counter = itertools.count()

    def add(self, node, priority):
        """Thêm node; nếu state đã có thì thay node cũ (xóa lười: bản cũ bị bỏ qua ở pop)."""
        order = next(self._counter)
        self._entries[node.state] = (node, priority, order)
        heapq.heappush(self._heap, (priority, order, node.state))

    def pop(self):
        while self._heap:
            _, order, state = heapq.heappop(self._heap)
            entry = self._entries.get(state)
            if entry is not None and entry[2] == order:
                del self._entries[state]
                return entry[0]
        raise IndexError("pop from empty frontier")

    def __contains__(self, state):
        return state in self._entries

    def priority_of(self, state):
        return self._entries[state][1]

    def __len__(self):
        return len(self._entries)

```

- problem.py:
```
class Problem:
    """Bài toán "1 robot đi cứu hết nạn nhân" cho Uninformed + Informed.

    State = (pos, victims, battery): vị trí robot, frozenset nạn nhân còn lại, pin còn lại.
    """

    def __init__(self, grid, robot):
        self.grid = grid
        self.robot = robot

    @property
    def initial_state(self):
        return (
            tuple(self.robot.start),
            frozenset(self.grid.victims()),
            self.robot.battery,
        )

    def is_goal(self, state):
        return len(state[1]) == 0

    def actions(self, state):
        """Cứu ô đang đứng (nếu có nạn nhân), rồi đi lên, xuống, phải, trái nếu đủ pin."""
        pos, victims, battery = state
        result = []
        if pos in victims:
            result.append(("rescue", pos))
        for nxt in self.grid.neighbors(pos, self.robot.can_enter_hazard):
            if self.grid.cost(nxt) <= battery:
                result.append(("move", nxt))
        return result

    def result(self, state, action):
        pos, victims, battery = state
        kind, target = action
        if kind == "rescue":
            return (pos, victims - {pos}, battery)
        return (target, victims, battery - self.grid.cost(target))

    def step_cost(self, state, action):
        kind, target = action
        if kind == "rescue":
            return 0
        return self.grid.cost(target)

    def heuristic(self, state):
        """h = Manhattan đến nạn nhân gần nhất + (số nạn nhân còn lại - 1)."""
        pos, victims, _ = state
        if not victims:
            return 0
        nearest = min(abs(pos[0] - v[0]) + abs(pos[1] - v[1]) for v in victims)
        return nearest + len(victims) - 1

```

- registry.py:
```
import importlib
import inspect
import pkgutil

from backend.algorithms.base import Algorithm

# Tên hiển thị của 6 nhóm, theo thứ tự hiện trong dropdown
GROUP_NAMES = {
    "uninformed": "Uninformed Search",
    "informed": "Informed Search",
    "local": "Local Search",
    "complex_env": "Searching in Complex Environments",
    "csp": "Constraint Satisfaction Problems",
    "adversarial": "Adversarial Search",
}

_algorithms = None  # {id: đối tượng thuật toán}, quét 1 lần rồi nhớ lại


def _load():
    global _algorithms
    if _algorithms is not None:
        return
    _algorithms = {}
    for group_id in GROUP_NAMES:
        package = importlib.import_module(f"backend.algorithms.{group_id}")
        for module_info in pkgutil.iter_modules(package.__path__):
            module = importlib.import_module(f"{package.__name__}.{module_info.name}")
            for _, cls in inspect.getmembers(module, inspect.isclass):
                # Chỉ lấy class được định nghĩa trong chính file này,
                # bỏ qua class import từ nơi khác (như Algorithm)
                if (
                    issubclass(cls, Algorithm)
                    and cls is not Algorithm
                    and cls.__module__ == module.__name__
                ):
                    _algorithms[cls.id] = cls()


def get_groups():
    """Dữ liệu cho GET /api/algorithms. Nhóm chưa có thuật toán thì bỏ qua."""
    _load()
    groups = []
    for group_id, group_name in GROUP_NAMES.items():
        items = [
            {"id": a.id, "name": a.name}
            for a in _algorithms.values()
            if a.group == group_id
        ]
        if items:
            groups.append({"id": group_id, "name": group_name, "algorithms": items})
    return {"groups": groups}


def get_algorithm(algorithm_id):
    """Tìm thuật toán theo id, không thấy thì trả None (routes.py sẽ trả 404)."""
    _load()
    return _algorithms.get(algorithm_id)

```

- routes.py:
```
from flask import Blueprint, jsonify, request

from backend.algorithms import registry
from backend.core.grid import Grid
from backend.core.recorder import Recorder
from backend.core.robot import Robot

api = Blueprint("api", __name__, url_prefix="/api")


@api.get("/algorithms")
def list_algorithms():
    return jsonify(registry.get_groups())


@api.post("/run")
def run_algorithm():
    data = request.get_json()

    algorithm = registry.get_algorithm(data["algorithm"])
    if algorithm is None:
        return jsonify(
            {"error": f"Không tìm thấy thuật toán '{data['algorithm']}'"}
        ), 404

    grid = Grid(data["grid"])
    robots = [
        Robot(
            id=r["id"],
            start=tuple(r["start"]),
            battery=int(r["battery"]),
            can_enter_hazard=bool(r["can_enter_hazard"]),
        )
        for r in data["robots"]
    ]
    hazard = tuple(data["hazard"]) if data.get("hazard") else None
    victim_count = grid.count_victims()  # đếm trước khi chạy
    recorder = Recorder()

    solved = algorithm.run(grid, robots, hazard, recorder)

    if solved:
        status = "solved"
        message = f"Đã cứu {victim_count} nạn nhân"
    else:
        status = "no_solution"
        message = "Không tìm được lời giải"

    response = {
        "status": status,
        "message": message,
        "fog": recorder.fog,
        "steps": recorder.steps,
    }
    if recorder.output is not None:
        response["output"] = recorder.output
    return jsonify(response)

```

- grid.py:
```
EMPTY = "E"
OBSTACLE = "O"
HAZARD = "H"
VICTIM = "V"

# Chi phí (pin) khi đi vào ô H. Ô E và V tốn 1.
HAZARD_COST = 5

# Thứ tự cố định: lên, xuống, phải, trái
DIRECTIONS = [(-1, 0), (1, 0), (0, 1), (0, -1)]


class Grid:
    def __init__(self, cells):
        # Copy để không làm hỏng dữ liệu gốc của người gọi
        self.cells = [list(row) for row in cells]
        self.rows = len(self.cells)
        self.cols = len(self.cells[0]) if self.rows else 0

    def get(self, pos):
        row, col = pos
        return self.cells[row][col]

    def in_bounds(self, pos):
        row, col = pos
        return 0 <= row < self.rows and 0 <= col < self.cols

    def cost(self, pos):
        """Pin tốn khi đi vào ô này."""
        return HAZARD_COST if self.get(pos) == HAZARD else 1

    def can_enter(self, pos, can_enter_hazard=True):
        """Robot có đi vào được ô này không (không phải O; không phải H nếu thiếu năng lực)."""
        if not self.in_bounds(pos):
            return False
        cell = self.get(pos)
        if cell == OBSTACLE:
            return False
        if cell == HAZARD and not can_enter_hazard:  # noqa: SIM103
            return False
        return True

    def neighbors(self, pos, can_enter_hazard=True):
        """Các ô kề (4 hướng) mà robot đi vào được, theo thứ tự DIRECTIONS."""
        row, col = pos
        result = []
        for d_row, d_col in DIRECTIONS:
            nxt = (row + d_row, col + d_col)
            if self.can_enter(nxt, can_enter_hazard):
                result.append(nxt)
        return result

    def victims(self):
        """Vị trí các nạn nhân, quét theo hàng từ trên xuống, trái sang phải."""
        return [
            (r, c)
            for r in range(self.rows)
            for c in range(self.cols)
            if self.cells[r][c] == VICTIM
        ]

    def count_victims(self):
        return len(self.victims())

```

- recorder.py:
```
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

```

- robot.py:
```
from dataclasses import dataclass


@dataclass
class Robot:
    id: str  # "R1", "R2"...
    start: tuple  # (row, col)
    battery: int  # pin ban đầu
    can_enter_hazard: bool  # có được vào ô H không

```

- app.py:
```
from pathlib import Path

from flask import Flask

from backend.api.routes import api

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


def create_app():
    # static_url_path="" để /css/theme.css, /js/main.js trỏ thẳng vào thư mục frontend
    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
    app.register_blueprint(api)

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    return app

```
