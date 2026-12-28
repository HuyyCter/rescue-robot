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
