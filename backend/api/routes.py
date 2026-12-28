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
