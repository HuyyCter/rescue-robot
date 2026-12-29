"""Performance & Resource Usage Linter cho dự án Robot Tìm Kiếm Nạn Nhân.

Kiểm tra 2 tiêu chí runtime:
1. Bảo vệ tài nguyên máy (RAM): theo dõi RAM hệ thống liên tục; nếu đạt >= 90%
   sẽ ngắt ngay tiến trình đang chạy thuật toán để tránh tràn RAM / treo máy.
2. Kiểm tra drop khung hình trên UI: đảm bảo tốc độ khung hình không tụt xuống
   dưới 10 FPS khi phát lại thuật toán trên giao diện (`scripts/lint_ui_fps.mjs`).
"""

from __future__ import annotations

import argparse
import ctypes
import json
import platform
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

DEFAULT_MAX_RAM_PERCENT = 90.0
DEFAULT_MIN_FPS = 10.0
DEFAULT_ALGO_TIMEOUT_SECONDS = 5.0
DEFAULT_POLL_INTERVAL_SECONDS = 0.05


class MemoryLimitExceededError(RuntimeError):
    """Ném ra khi mức sử dụng RAM hệ thống chạm hoặc vượt ngưỡng cho phép."""


class _MemoryStatusEx(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def get_ram_usage_percent() -> float:
    """Trả về phần trăm RAM hệ thống đang sử dụng (0.0 .. 100.0), không cần thư viện ngoài."""
    system = platform.system()

    if system == "Windows":
        status = _MemoryStatusEx()
        status.dwLength = ctypes.sizeof(_MemoryStatusEx)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            if status.ullTotalPhys > 0:
                used = status.ullTotalPhys - status.ullAvailPhys
                return (used / status.ullTotalPhys) * 100.0
            return float(status.dwMemoryLoad)
        return 0.0

    if system == "Linux":
        meminfo = Path("/proc/meminfo")
        if meminfo.exists():
            values: dict[str, int] = {}
            for line in meminfo.read_text(encoding="utf-8").splitlines():
                parts = line.split()
                if len(parts) >= 2:
                    values[parts[0].rstrip(":")] = int(parts[1])
            total = values.get("MemTotal", 0)
            available = values.get("MemAvailable", values.get("MemFree", 0))
            if total > 0:
                return ((total - available) / total) * 100.0
        return 0.0

    if system == "Darwin":
        try:
            total_bytes = int(
                subprocess.check_output(
                    ["sysctl", "-n", "hw.memsize"], text=True
                ).strip()
            )
            vm_out = subprocess.check_output(["vm_stat"], text=True)
            page_size = 4096
            pages: dict[str, int] = {}
            for line in vm_out.splitlines():
                if "page size of" in line:
                    page_size = int(line.split("page size of")[1].split()[0])
                elif ":" in line:
                    key, val = line.split(":", 1)
                    digits = val.strip().rstrip(".")
                    if digits.isdigit():
                        pages[key.strip()] = int(digits)
            free_pages = pages.get("Pages free", 0) + pages.get("Pages speculative", 0)
            inactive_pages = pages.get("Pages inactive", 0)
            available_bytes = (free_pages + inactive_pages) * page_size
            if total_bytes > 0:
                return max(
                    0.0,
                    min(100.0, ((total_bytes - available_bytes) / total_bytes) * 100.0),
                )
        except (OSError, ValueError, subprocess.SubprocessError):
            return 0.0

    return 0.0


def ensure_ram_below_limit(
    max_ram_percent: float = DEFAULT_MAX_RAM_PERCENT,
    *,
    ram_reader=get_ram_usage_percent,
    context: str = "",
) -> float:
    """Kiểm tra RAM hiện tại; nếu >= max_ram_percent thì ném MemoryLimitExceededError."""
    used = float(ram_reader())
    if used >= max_ram_percent:
        loc = f" tại '{context}'" if context else ""
        raise MemoryLimitExceededError(
            f"Ngắt khẩn cấp{loc}: RAM hệ thống đạt {used:.1f}% "
            f"(vượt ngưỡng {max_ram_percent:.1f}%)."
        )
    return used


@dataclass
class GuardedRunResult:
    returncode: int
    stdout: str
    stderr: str
    peak_ram_percent: float
    aborted_by_ram: bool = False
    timed_out: bool = False


def run_subprocess_with_ram_guard(
    cmd: list[str],
    *,
    max_ram_percent: float = DEFAULT_MAX_RAM_PERCENT,
    timeout_seconds: float = DEFAULT_ALGO_TIMEOUT_SECONDS,
    poll_interval: float = DEFAULT_POLL_INTERVAL_SECONDS,
    ram_reader=get_ram_usage_percent,
    cwd: Path | None = None,
) -> GuardedRunResult:
    """Chạy tiến trình con kèm watchdog RAM: chạm >= max_ram_percent là kill ngay."""
    peak_ram = ensure_ram_below_limit(
        max_ram_percent, ram_reader=ram_reader, context=" ".join(cmd[:3])
    )

    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd or REPO_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    start_time = time.monotonic()

    try:
        while proc.poll() is None:
            current_ram = float(ram_reader())
            peak_ram = max(peak_ram, current_ram)

            if current_ram >= max_ram_percent:
                proc.terminate()
                try:
                    proc.wait(timeout=1.0)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=1.0)
                out, err = proc.communicate()
                return GuardedRunResult(
                    returncode=-9,
                    stdout=out,
                    stderr=err,
                    peak_ram_percent=peak_ram,
                    aborted_by_ram=True,
                )

            if time.monotonic() - start_time >= timeout_seconds:
                proc.terminate()
                try:
                    proc.wait(timeout=1.0)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=1.0)
                out, err = proc.communicate()
                return GuardedRunResult(
                    returncode=-15,
                    stdout=out,
                    stderr=err,
                    peak_ram_percent=peak_ram,
                    timed_out=True,
                )

            time.sleep(poll_interval)

        out, err = proc.communicate()
        return GuardedRunResult(
            returncode=proc.returncode,
            stdout=out,
            stderr=err,
            peak_ram_percent=peak_ram,
        )
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=1.0)


def _build_benchmark_payload(group_id: str) -> dict:
    cells = [
        ["E", "H", "E", "E", "V"],
        ["E", "O", "E", "H", "E"],
        ["E", "E", "E", "O", "E"],
        ["H", "E", "V", "E", "E"],
        ["E", "E", "E", "E", "V"],
    ]
    robots = [
        {"id": "R1", "start": [0, 0], "battery": 50, "can_enter_hazard": True},
        {"id": "R2", "start": [4, 0], "battery": 50, "can_enter_hazard": False},
    ]
    hazard = [2, 2] if group_id == "adversarial" else None
    return {"cells": cells, "robots": robots, "hazard": hazard}


def _run_worker_algorithm(algo_id: str, group_id: str, out_path: str) -> int:
    """Chế độ worker chạy trong subprocess để cô lập hoàn toàn bộ nhớ của thuật toán."""
    from backend.algorithms import registry
    from backend.core.grid import Grid
    from backend.core.recorder import Recorder
    from backend.core.robot import Robot

    algo = registry.get_algorithm(algo_id)
    if algo is None:
        print(f"Không tìm thấy thuật toán '{algo_id}'", file=sys.stderr)
        return 1

    payload = _build_benchmark_payload(group_id)
    grid = Grid(payload["cells"])
    robots = [
        Robot(
            id=r["id"],
            start=tuple(r["start"]),
            battery=int(r["battery"]),
            can_enter_hazard=bool(r["can_enter_hazard"]),
        )
        for r in payload["robots"]
    ]
    hazard = tuple(payload["hazard"]) if payload["hazard"] else None
    recorder = Recorder()
    algo.run(grid, robots, hazard, recorder)

    trace = {
        "name": f"algo:{group_id}/{algo_id}",
        "setup": payload,
        "fog": recorder.fog,
        "output": recorder.output,
        "steps": recorder.steps,
    }
    Path(out_path).write_text(json.dumps(trace), encoding="utf-8")
    return 0


def collect_algorithm_traces(
    *,
    max_ram_percent: float = DEFAULT_MAX_RAM_PERCENT,
    timeout_seconds: float = DEFAULT_ALGO_TIMEOUT_SECONDS,
) -> tuple[list[dict], bool]:
    """Chạy mọi thuật toán đã đăng ký dưới RAM watchdog; trả về (traces, ok)."""
    from backend.algorithms import registry

    groups = registry.get_groups()["groups"]
    entries = [
        (group["id"], item["id"]) for group in groups for item in group["algorithms"]
    ]

    if not entries:
        current_ram = ensure_ram_below_limit(max_ram_percent, context="algorithm_scan")
        print(
            f"[RAM GUARD] [PASS] Chưa có thuật toán nào được đăng ký "
            f"(RAM hiện tại: {current_ram:.1f}% < {max_ram_percent:.1f}%)."
        )
        return [], True

    traces: list[dict] = []
    all_ok = True

    with tempfile.TemporaryDirectory(prefix="rescue_perf_") as tmp_dir:
        for group_id, algo_id in entries:
            trace_file = Path(tmp_dir) / f"{group_id}_{algo_id}.json"
            result = run_subprocess_with_ram_guard(
                [
                    sys.executable,
                    str(Path(__file__).resolve()),
                    "--worker-algo",
                    algo_id,
                    "--worker-group",
                    group_id,
                    "--worker-out",
                    str(trace_file),
                ],
                max_ram_percent=max_ram_percent,
                timeout_seconds=timeout_seconds,
            )

            if result.aborted_by_ram:
                print(
                    f"[RAM GUARD] [FAIL] {group_id}/{algo_id}: ngắt khẩn cấp vì RAM đạt "
                    f"{result.peak_ram_percent:.1f}% (ngưỡng {max_ram_percent:.1f}%).",
                    file=sys.stderr,
                )
                all_ok = False
                continue

            if result.timed_out:
                print(
                    f"[RAM GUARD] [FAIL] {group_id}/{algo_id}: quá thời gian "
                    f"{timeout_seconds:.1f}s (peak RAM: {result.peak_ram_percent:.1f}%).",
                    file=sys.stderr,
                )
                all_ok = False
                continue

            if result.returncode != 0 or not trace_file.exists():
                print(
                    f"[RAM GUARD] [FAIL] {group_id}/{algo_id}: thoát mã {result.returncode}. "
                    f"{result.stderr.strip()}",
                    file=sys.stderr,
                )
                all_ok = False
                continue

            traces.append(json.loads(trace_file.read_text(encoding="utf-8")))
            print(
                f"[RAM GUARD] [PASS] {group_id}/{algo_id}: "
                f"peak_ram={result.peak_ram_percent:.1f}% (< {max_ram_percent:.1f}%)"
            )

    return traces, all_ok


def run_ui_fps_linter(
    traces: list[dict],
    *,
    min_fps: float = DEFAULT_MIN_FPS,
    max_ram_percent: float = DEFAULT_MAX_RAM_PERCENT,
) -> bool:
    """Gọi `node scripts/lint_ui_fps.mjs` để kiểm tra drop khung hình trên UI."""
    script_path = REPO_ROOT / "scripts" / "lint_ui_fps.mjs"
    with tempfile.TemporaryDirectory(prefix="rescue_ui_fps_") as tmp_dir:
        traces_file = Path(tmp_dir) / "traces.json"
        traces_file.write_text(json.dumps(traces), encoding="utf-8")

        result = run_subprocess_with_ram_guard(
            [
                "node",
                str(script_path),
                "--min-fps",
                str(min_fps),
                "--max-ram",
                str(max_ram_percent),
                "--traces",
                str(traces_file),
            ],
            max_ram_percent=max_ram_percent,
            timeout_seconds=30.0,
        )

    if result.stdout:
        print(result.stdout.rstrip())
    if result.stderr:
        print(result.stderr.rstrip(), file=sys.stderr)

    if result.aborted_by_ram:
        print(
            f"[UI FPS LINT] [FAIL] Ngắt khẩn cấp vì RAM đạt {result.peak_ram_percent:.1f}%.",
            file=sys.stderr,
        )
        return False
    if result.timed_out:
        print(
            "[UI FPS LINT] [FAIL] Quá thời gian kiểm tra FPS trên UI.", file=sys.stderr
        )
        return False
    return result.returncode == 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Linter kiểm tra RAM (< 90%) và tốc độ khung hình UI (>= 10 FPS)."
    )
    parser.add_argument(
        "--min-fps",
        type=float,
        default=DEFAULT_MIN_FPS,
        help="Ngưỡng FPS tối thiểu cho UI (mặc định: 10.0).",
    )
    parser.add_argument(
        "--max-ram",
        type=float,
        default=DEFAULT_MAX_RAM_PERCENT,
        help="Ngưỡng phần trăm RAM hệ thống sẽ ngắt ngay (mặc định: 90.0).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_ALGO_TIMEOUT_SECONDS,
        help="Thời gian tối đa (giây) cho mỗi thuật toán (mặc định: 5.0).",
    )
    parser.add_argument("--worker-algo", default=None, help=argparse.SUPPRESS)
    parser.add_argument("--worker-group", default=None, help=argparse.SUPPRESS)
    parser.add_argument("--worker-out", default=None, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    if args.worker_algo:
        return _run_worker_algorithm(
            args.worker_algo, args.worker_group, args.worker_out
        )

    try:
        ensure_ram_below_limit(args.max_ram, context="startup")
    except MemoryLimitExceededError as exc:
        print(f"[RAM GUARD] [FAIL] {exc}", file=sys.stderr)
        return 2

    traces, algos_ok = collect_algorithm_traces(
        max_ram_percent=args.max_ram,
        timeout_seconds=args.timeout,
    )
    ui_ok = run_ui_fps_linter(
        traces,
        min_fps=args.min_fps,
        max_ram_percent=args.max_ram,
    )
    return 0 if (algos_ok and ui_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
