from backend.algorithms.node import Node, PriorityFrontier, child_node, record_path
from backend.algorithms.problem import Problem
from backend.core.grid import HAZARD_COST, Grid
from backend.core.recorder import Recorder
from backend.core.robot import Robot


def test_grid_basics_and_neighbors():
    raw = [
        ["E", "V", "O"],
        ["H", "E", "V"],
    ]
    grid = Grid(raw)
    raw[0][0] = "O"  # đảm bảo Grid đã copy dữ liệu gốc

    assert grid.rows == 2
    assert grid.cols == 3
    assert grid.get((0, 0)) == "E"
    assert grid.cost((0, 0)) == 1
    assert grid.cost((0, 1)) == 1
    assert grid.cost((1, 0)) == HAZARD_COST
    assert grid.victims() == [(0, 1), (1, 2)]
    assert grid.count_victims() == 2

    # Từ (0, 0): xuống là H, phải là V (thứ tự DIRECTIONS: lên, xuống, phải, trái)
    assert grid.neighbors((0, 0), can_enter_hazard=True) == [(1, 0), (0, 1)]
    assert grid.neighbors((0, 0), can_enter_hazard=False) == [(0, 1)]
    assert not grid.can_enter((0, 2), can_enter_hazard=True)
    assert not grid.can_enter((-1, 0), can_enter_hazard=True)


def test_recorder_records_all_step_types():
    rec = Recorder()
    assert rec.fog is False
    assert rec.output is None

    rec.set_fog()
    rec.set_output("chi tiet")
    rec.reveal("R1", [(0, 0), (0, 1)])
    rec.move("R1", (0, 1), 19)
    rec.rescue("R1", (0, 1))
    rec.hazard_move((1, 1))

    assert rec.fog is True
    assert rec.output == "chi tiet"
    assert rec.steps == [
        {"type": "reveal", "robot_id": "R1", "cells": [[0, 0], [0, 1]]},
        {"type": "move", "robot_id": "R1", "to": [0, 1], "battery": 19},
        {"type": "rescue", "robot_id": "R1", "at": [0, 1]},
        {"type": "hazard_move", "to": [1, 1]},
    ]


def test_problem_actions_result_and_heuristic():
    grid = Grid(
        [
            ["V", "H"],
            ["E", "V"],
        ]
    )
    robot = Robot(id="R1", start=(0, 0), battery=3, can_enter_hazard=True)
    problem = Problem(grid, robot)

    init = problem.initial_state
    assert init == ((0, 0), frozenset({(0, 0), (1, 1)}), 3)
    assert not problem.is_goal(init)
    # Đứng trên V nên rescue trước; pin=3 không đủ vào H (cost=5), chỉ đi xuống (1, 0)
    assert problem.actions(init) == [("rescue", (0, 0)), ("move", (1, 0))]
    # h = Manhattan đến (0,0) là 0 + (2 - 1) = 1
    assert problem.heuristic(init) == 1

    after_rescue = problem.result(init, ("rescue", (0, 0)))
    assert after_rescue == ((0, 0), frozenset({(1, 1)}), 3)
    assert problem.step_cost(init, ("rescue", (0, 0))) == 0
    # h = Manhattan từ (0,0) đến (1,1) là 2 + (1 - 1) = 2
    assert problem.heuristic(after_rescue) == 2

    after_move = problem.result(after_rescue, ("move", (1, 0)))
    assert after_move == ((1, 0), frozenset({(1, 1)}), 2)
    assert problem.step_cost(after_rescue, ("move", (1, 0))) == 1


def test_priority_frontier_order_and_replace():
    frontier = PriorityFrontier()
    n1 = Node("A")
    n2 = Node("B")
    n3 = Node("C")
    n2_better = Node("B", step_cost=1)

    frontier.add(n1, 5)
    frontier.add(n2, 5)
    frontier.add(n3, 2)
    assert "B" in frontier
    assert frontier.priority_of("B") == 5
    assert len(frontier) == 3

    # Thay thế B với priority tốt hơn
    frontier.add(n2_better, 1)
    assert len(frontier) == 3
    assert frontier.priority_of("B") == 1

    assert frontier.pop() is n2_better
    assert frontier.pop() is n3
    assert frontier.pop() is n1
    assert len(frontier) == 0


def test_record_path():
    grid = Grid([["E", "V"]])
    robot = Robot(id="R1", start=(0, 0), battery=10, can_enter_hazard=True)
    problem = Problem(grid, robot)

    root = Node(problem.initial_state)
    n1 = child_node(problem, root, ("move", (0, 1)))
    n2 = child_node(problem, n1, ("rescue", (0, 1)))

    rec = Recorder()
    record_path(n2, robot.id, rec)
    assert rec.steps == [
        {"type": "move", "robot_id": "R1", "to": [0, 1], "battery": 9},
        {"type": "rescue", "robot_id": "R1", "at": [0, 1]},
    ]
