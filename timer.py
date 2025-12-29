from __future__ import annotations

from dataclasses import dataclass
import time


@dataclass(frozen=True)
class PomodoroConfig:
    focus_minutes: int = 25
    short_break_minutes: int = 5
    long_break_minutes: int = 15
    long_break_every: int = 4  # after N focus sessions


def plan_next_block(focus_count_completed: int, cfg: PomodoroConfig) -> tuple[str, int]:
    """
    Returns (label, minutes).
    focus_count_completed = number of completed focus sessions so far.
    """
    # After each focus, you take a break. Long break every Nth focus.
    if (focus_count_completed % cfg.long_break_every) == 0 and focus_count_completed != 0:
        return ("Long break", cfg.long_break_minutes)
    return ("Short break", cfg.short_break_minutes)


def format_mmss(seconds: int) -> str:
    m = seconds // 60
    s = seconds % 60
    return f"{m:02d}:{s:02d}"


def run_countdown(seconds: int, *, tick: float = 1.0) -> None:
    """
    A simple countdown printer.
    """
    end = time.time() + seconds
    while True:
        remaining = int(end - time.time())
        if remaining <= 0:
            print("\r00:00", end="", flush=True)
            print()
            return
        print(f"\r{format_mmss(remaining)}", end="", flush=True)
        time.sleep(tick)
