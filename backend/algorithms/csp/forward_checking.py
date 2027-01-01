from backend.algorithms.base import Algorithm
from backend.algorithms.csp.csp_model import RescueCSP


def backtracking_search(csp, trace):
    return backtrack({}, csp, trace)


def backtrack(assignment, csp, trace):
    if len(assignment) == len(csp.variables):  # assignment is complete
        return assignment
    var = select_unassigned_variable(assignment, csp)
    for value in csp.domains[var]:  # ORDER-DOMAIN-VALUES: R1, R2...
        if csp.is_consistent(var, value, assignment):
            assignment[var] = value
            old_domains = csp.domains
            inferences = inference(assignment, csp, value)
            rest = [v for v in csp.variables if v not in assignment]
            if all(inferences[v] for v in rest):  # inferences ≠ failure
                trace.append(
                    (var, value, inferences, rest, "Đi tiếp" if rest else "Solution")
                )
                csp.domains = inferences  # add inferences
                result = backtrack(assignment, csp, trace)
                if result is not None:
                    return result
            else:
                trace.append((var, value, inferences, rest, "Backtrack"))
            del assignment[var]  # remove {var = value}
            csp.domains = old_domains  # remove inferences
    if assignment:
        trace.append((var, None, None, [], "Hết giá trị → Backtrack"))
    return None  # failure


def select_unassigned_variable(assignment, csp):
    return next(v for v in csp.variables if v not in assignment)


def inference(assignment, csp, value):
    """Forward checking: gạch `value` khỏi miền của biến chưa gán nếu không còn đủ pin.

    Trả về bản miền mới (miền cũ giữ nguyên để khôi phục khi quay lui).
    Miền rỗng nghĩa là failure.
    """
    domains = dict(csp.domains)
    for var in csp.variables:
        if var not in assignment and value in domains[var]:  # noqa: SIM102
            if not csp.is_consistent(var, value, assignment):
                domains[var] = [r for r in domains[var] if r != value]
    return domains


def format_output(csp, initial_domains, trace, solution):
    names = {v: chr(ord("A") + i) for i, v in enumerate(csp.variables)}

    def show(domains, variables):
        return ", ".join(
            f"{names[v]}={{{','.join(domains[v])}}}" if domains[v] else f"{names[v]}=∅"
            for v in variables
        )

    lines = ["Nạn nhân: " + ", ".join(f"{names[v]} {v}" for v in csp.variables)]
    lines.append("Miền ban đầu: " + show(initial_domains, csp.variables))
    lines.append("Var | Value | Forward Checking | Result")
    for var, value, domains, rest, result in trace:
        if value is None:
            lines.append(f"{names[var]} | – | – | {result}")
        else:
            checked = show(domains, rest) if rest else "(hết biến)"
            lines.append(f"{names[var]} | {value} | {checked} | {result}")
    if solution is None:
        lines.append("Không có phân công hợp lệ")
    else:
        parts = []
        for rid in csp.robots:
            group = [names[v] for v in csp.variables if solution[v] == rid]
            parts.append(f"{rid}: {', '.join(group) or '(không nhận)'}")
        lines.append("Phân công: " + "; ".join(parts))
    return "\n".join(lines)


class ForwardChecking(Algorithm):
    id = "forward_checking"
    name = "Backtracking + Forward Checking"
    group = "csp"

    def run(self, grid, robots, hazard, recorder):
        csp = RescueCSP(grid, robots)
        if not csp.variables:
            return True
        initial_domains = csp.domains
        trace = []
        solution = None
        if all(initial_domains.values()):  # có miền rỗng thì không cần tìm
            solution = backtracking_search(csp, trace)
        recorder.set_output(format_output(csp, initial_domains, trace, solution))
        if solution is None:
            return False  # không robot nào di chuyển
        for robot_id in csp.robots:
            group = [v for v in csp.variables if solution[v] == robot_id]
            order, _ = csp.best_order(robot_id, group)
            csp.tours[robot_id].record(order, robot_id, recorder)
        return True
