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
