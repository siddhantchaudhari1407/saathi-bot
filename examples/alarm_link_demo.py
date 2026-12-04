"""
Runnable example demonstrating how Saathi builds 1-tap phone alarm links
from IST (UTC+05:30) medicine or reminder timings.

Run:
    python examples/alarm_link_demo.py
"""

import sys
from pathlib import Path

# Allow importing from the repository root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from handlers.message import build_phone_alarm_link


def main() -> None:
    examples = [
        ("BP Tablet", "08:30", "1 pill after breakfast", True),
        ("Evening Walk", "18:00", "30 min walk in the park", False),
        ("Night Medicine", "21:15", "Metformin 1 tablet", True),
    ]

    for title, timing_ist, details, recurring in examples:
        url = build_phone_alarm_link(
            title=title,
            timing_str=timing_ist,
            details=details,
            recurring=recurring,
        )
        kind = "Daily Medicine" if recurring else "One-Time Reminder"
        print(f"[{kind}] {title} @ {timing_ist} IST")
        print(f"  -> {url}\n")


if __name__ == "__main__":
    main()
