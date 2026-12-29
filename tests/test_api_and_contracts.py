import pytest

from backend.algorithms import registry
from backend.app import create_app
from backend.core.grid import Grid


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_index_and_algorithms_endpoint(client):
    res_index = client.get("/")
    assert res_index.status_code == 200
    assert b"Robot" in res_index.data

    res_algos = client.get("/api/algorithms")
    assert res_algos.status_code == 200
    data = res_algos.get_json()
    assert "groups" in data
    assert isinstance(data["groups"], list)


def test_run_unknown_algorithm_returns_404(client):
    res = client.post(
        "/api/run",
        json={
            "algorithm": "nonexistent_algo",
            "grid": [["E", "V"]],
            "robots": [
                {
                    "id": "R1",
                    "start": [0, 0],
                    "battery": 10,
                    "can_enter_hazard": True,
                }
            ],
            "hazard": None,
        },
    )
    assert res.status_code == 404
    assert "error" in res.get_json()


def test_registry_entries_are_valid():
    groups = registry.get_groups()["groups"]
    seen_ids = set()
    for group in groups:
        assert group["id"] in registry.GROUP_NAMES
        for item in group["algorithms"]:
            algo_id = item["id"]
            assert algo_id
            assert item["name"]
            assert algo_id not in seen_ids
            seen_ids.add(algo_id)
            algo = registry.get_algorithm(algo_id)
            assert algo is not None
            assert algo.group == group["id"]


def _all_registered_algorithms():
    items = []
    for group in registry.get_groups()["groups"]:
        for algo in group["algorithms"]:
            items.append((group["id"], algo["id"]))
    return items


def _assert_steps_follow_contract(cells, robots_payload, data):
    grid = Grid(cells)
    robot_state = {
        r["id"]: {
            "pos": tuple(r["start"]),
            "battery": r["battery"],
            "can_enter_hazard": r["can_enter_hazard"],
        }
        for r in robots_payload
    }
    rescued = set()

    for step in data["steps"]:
        step_type = step["type"]
        if step_type == "move":
            rid = step["robot_id"]
            assert rid in robot_state
            cur = robot_state[rid]
            nxt = tuple(step["to"])
            # Di chuyển đúng 1 ô kề (4 hướng)
            dist = abs(cur["pos"][0] - nxt[0]) + abs(cur["pos"][1] - nxt[1])
            assert dist == 1
            assert grid.can_enter(nxt, cur["can_enter_hazard"])
            expected_battery = cur["battery"] - grid.cost(nxt)
            assert expected_battery >= 0
            assert step["battery"] == expected_battery
            cur["pos"] = nxt
            cur["battery"] = expected_battery
        elif step_type == "rescue":
            rid = step["robot_id"]
            assert rid in robot_state
            at = tuple(step["at"])
            assert robot_state[rid]["pos"] == at
            assert grid.get(at) == "V"
            rescued.add(at)

    if data["status"] == "solved":
        assert rescued == set(grid.victims())


def test_registered_algorithms_follow_data_contract(client):
    algorithms = _all_registered_algorithms()
    if not algorithms:
        pytest.skip("Chưa có thuật toán nào được cài đặt trong backend/algorithms/")

    cells = [
        ["E", "H", "V"],
        ["E", "E", "E"],
        ["O", "E", "V"],
    ]
    robots = [
        {"id": "R1", "start": [0, 0], "battery": 30, "can_enter_hazard": True},
        {"id": "R2", "start": [1, 0], "battery": 30, "can_enter_hazard": False},
    ]

    for group_id, algo_id in algorithms:
        hazard = [2, 1] if group_id == "adversarial" else None
        res = client.post(
            "/api/run",
            json={
                "algorithm": algo_id,
                "grid": cells,
                "robots": robots,
                "hazard": hazard,
            },
        )
        assert res.status_code == 200, f"{algo_id} trả lỗi {res.status_code}"
        data = res.get_json()
        assert data["status"] in {"solved", "no_solution"}
        assert isinstance(data["message"], str)
        assert isinstance(data["fog"], bool)
        assert isinstance(data["steps"], list)
        _assert_steps_follow_contract(cells, robots, data)


def test_registered_algorithms_handle_edge_cases(client):
    algorithms = _all_registered_algorithms()
    if not algorithms:
        pytest.skip("Chưa có thuật toán nào được cài đặt trong backend/algorithms/")

    # Trường hợp 1: 0 nạn nhân
    empty_cells = [["E", "E"], ["E", "E"]]
    robots = [{"id": "R1", "start": [0, 0], "battery": 10, "can_enter_hazard": True}]

    # Trường hợp 2: Nạn nhân bị vật cản bao kín (vô nghiệm)
    blocked_cells = [
        ["E", "O", "V"],
        ["E", "O", "O"],
        ["E", "E", "E"],
    ]

    for group_id, algo_id in algorithms:
        hazard = [1, 1] if group_id == "adversarial" else None

        res_empty = client.post(
            "/api/run",
            json={
                "algorithm": algo_id,
                "grid": empty_cells,
                "robots": robots,
                "hazard": hazard,
            },
        )
        assert res_empty.status_code == 200
        assert res_empty.get_json()["status"] in {"solved", "no_solution"}

        res_blocked = client.post(
            "/api/run",
            json={
                "algorithm": algo_id,
                "grid": blocked_cells,
                "robots": robots,
                "hazard": [2, 2] if group_id == "adversarial" else None,
            },
        )
        assert res_blocked.status_code == 200
        assert res_blocked.get_json()["status"] == "no_solution"
