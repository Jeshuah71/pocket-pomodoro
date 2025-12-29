from __future__ import annotations

import argparse
from pathlib import Path

from .timer import PomodoroConfig, plan_next_block, run_countdown
from .storage import SessionRecord, append_record, default_log_path, now_utc_iso


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pocket-pomodoro",
        description="A tiny terminal Pomodoro timer with JSON session logging.",
    )
    p.add_argument("--focus", type=int, default=25, help="Focus minutes (default: 25)")
    p.add_argument("--short-break", type=int, default=5, help="Short break minutes (default: 5)")
    p.add_argument("--long-break", type=int, default=15, help="Long break minutes (default: 15)")
    p.add_argument("--long-break-every", type=int, default=4, help="Long break every N focus sessions (default: 4)")
    p.add_argument("--sets", type=int, default=1, help="How many focus sessions to run (default: 1)")
    p.add_argument("--log-path", type=str, default="", help="Override log file path")
    p.add_argument("--bell", action="store_true", help="Ring terminal bell at the end of each block")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    cfg = PomodoroConfig(
        focus_minutes=max(1, args.focus),
        short_break_minutes=max(1, args.short_break),
        long_break_minutes=max(1, args.long_break),
        long_break_every=max(1, args.long_break_every),
    )

    log_path = Path(args.log_path).expanduser() if args.log_path else default_log_path()

    focus_completed = 0
    total_focus_to_run = max(1, args.sets)

    for i in range(total_focus_to_run):
        # Focus block
        print(f"Focus session {i+1}/{total_focus_to_run} — {cfg.focus_minutes} min")
        run_countdown(cfg.focus_minutes * 60)
        append_record(log_path, SessionRecord(kind="focus", minutes=cfg.focus_minutes, completed_at_utc=now_utc_iso()))
        focus_completed += 1
        if args.bell:
            print("\a", end="")

        if i == total_focus_to_run - 1:
            break

        # Break block
        label, mins = plan_next_block(focus_completed, cfg)
        kind = "long_break" if "Long" in label else "short_break"
        print(f"{label} — {mins} min")
        run_countdown(mins * 60)
        append_record(log_path, SessionRecord(kind=kind, minutes=mins, completed_at_utc=now_utc_iso()))
        if args.bell:
            print("\a", end="")

    print(f"Done! Logged to: {log_path}")
    return 0
