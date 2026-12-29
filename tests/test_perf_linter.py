import sys

import pytest

from scripts.lint_perf import (
    DEFAULT_MAX_RAM_PERCENT,
    DEFAULT_MIN_FPS,
    MemoryLimitExceededError,
    ensure_ram_below_limit,
    get_ram_usage_percent,
    run_subprocess_with_ram_guard,
    run_ui_fps_linter,
)


def test_get_ram_usage_percent_returns_valid_range():
    usage = get_ram_usage_percent()
    assert isinstance(usage, float)
    assert 0.0 <= usage <= 100.0


def test_ensure_ram_below_limit_passes_under_90_percent():
    used = ensure_ram_below_limit(
        DEFAULT_MAX_RAM_PERCENT,
        ram_reader=lambda: 72.5,
        context="unit_test",
    )
    assert used == 72.5


def test_ensure_ram_below_limit_aborts_at_90_percent():
    with pytest.raises(MemoryLimitExceededError):
        ensure_ram_below_limit(
            DEFAULT_MAX_RAM_PERCENT,
            ram_reader=lambda: 90.0,
            context="unit_test",
        )


def test_subprocess_ram_guard_kills_process_when_ram_hits_limit():
    readings = iter([50.0, 65.0, 91.2])

    def fake_ram_reader():
        return next(readings, 95.0)

    result = run_subprocess_with_ram_guard(
        [sys.executable, "-c", "import time; time.sleep(10)"],
        max_ram_percent=DEFAULT_MAX_RAM_PERCENT,
        timeout_seconds=3.0,
        poll_interval=0.02,
        ram_reader=fake_ram_reader,
    )
    assert result.aborted_by_ram is True
    assert result.peak_ram_percent >= DEFAULT_MAX_RAM_PERCENT
    assert result.returncode != 0


def test_ui_fps_linter_passes_minimum_10_fps():
    ok = run_ui_fps_linter(
        traces=[],
        min_fps=DEFAULT_MIN_FPS,
        max_ram_percent=99.9,
    )
    assert ok is True
