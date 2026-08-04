#!/usr/bin/env python3
"""Create a fair online/sleep schedule for a night shift."""

from __future__ import annotations

import argparse
from fractions import Fraction
from typing import Sequence


def parse_time(value: str) -> int:
    """Return seconds since midnight for HH:MM or HH:MM:SS."""
    parts = value.strip().split(":")
    if len(parts) not in (2, 3):
        raise ValueError("use HH:MM or HH:MM:SS")
    try:
        hour, minute = int(parts[0]), int(parts[1])
        second = int(parts[2]) if len(parts) == 3 else 0
    except ValueError as exc:
        raise ValueError("time must contain numbers") from exc
    if not 0 <= hour <= 23 or not 0 <= minute <= 59 or not 0 <= second <= 59:
        raise ValueError("time is outside the valid range")
    return hour * 3600 + minute * 60 + second


def format_clock(total_seconds: Fraction, show_seconds: bool) -> str:
    """Format an absolute offset as a clock time."""
    _, within_day = divmod(total_seconds, 86400)
    hour, remainder = divmod(within_day, 3600)
    minute, second = divmod(remainder, 60)
    if show_seconds or second:
        if second.denominator == 1:
            second_text = f"{second.numerator:02d}"
        else:
            second_text = f"{float(second):06.3f}".rstrip("0").rstrip(".")
            if float(second) < 10:
                second_text = "0" + second_text
        return f"{int(hour):02d}:{int(minute):02d}:{second_text}"
    return f"{int(hour):02d}:{int(minute):02d}"


def format_duration(seconds: Fraction) -> str:
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    pieces: list[str] = []
    if hours:
        pieces.append(f"{int(hours)}h")
    if minutes:
        pieces.append(f"{int(minutes)}m")
    if secs:
        value = str(secs.numerator) if secs.denominator == 1 else f"{float(secs):.3f}".rstrip("0").rstrip(".")
        pieces.append(f"{value}s")
    return " ".join(pieces) or "0m"


def online_groups(people: int) -> list[tuple[int, ...]]:
    if people == 2:
        return [(1,), (2,)]
    if people == 3:
        return [(1,), (2,), (3,)]
    if people == 4:
        return [(1, 2), (3, 4)]
    if people == 5:
        return [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)]
    raise ValueError("number of people must be from 2 to 5")


def build_schedule(people: int, start_text: str) -> str:
    start = parse_time(start_text)
    end = parse_time("10:30")
    if end <= start:
        end += 86400
    duration = end - start
    groups = online_groups(people)
    online_required = 1 if people <= 3 else 2
    block = Fraction(duration, len(groups))
    work_per_person = Fraction(duration * online_required, people)
    sleep_per_person = Fraction(duration) - work_per_person
    show_seconds = any(
        value.denominator != 1 or value % 60
        for value in (block, work_per_person, sleep_per_person)
    )

    start_display = format_clock(Fraction(start), show_seconds)
    end_display = format_clock(Fraction(start + duration), show_seconds)
    lines = [
        "╔══════════════════════════════════════╗",
        "║         NIGHT SHIFT SCHEDULE         ║",
        "╚══════════════════════════════════════╝",
        "",
        f"  Shift       {start_display} → {end_display}",
        f"  Team        {people} people",
        f"  Coverage    {online_required} {'person' if online_required == 1 else 'people'} online",
        "",
        "── ONLINE ROTATION ────────────────────",
    ]

    schedule_rows: list[tuple[str, str, str]] = []
    for index, group in enumerate(groups):
        block_start = Fraction(start) + index * block
        block_end = Fraction(start) + (index + 1) * block
        names = " + ".join(f"Person {person}" for person in group)
        schedule_rows.append(
            (
                format_clock(block_start, show_seconds),
                format_clock(block_end, show_seconds),
                names,
            )
        )
    time_width = max(len(value) for row in schedule_rows for value in row[:2])
    for row_start, row_end, names in schedule_rows:
        lines.append(f"  {row_start:>{time_width}} – {row_end:<{time_width}}    {names}")

    lines.extend(
        [
            "",
            "── EQUAL TIME FOR EVERYONE ────────────",
            f"  Online      {format_duration(work_per_person)}",
            f"  Sleeping    {format_duration(sleep_per_person)}",
        ]
    )
    if people == 5:
        lines.extend(
            [
                "",
                "  Note: Person 1's online blocks touch the",
                "  shift boundaries, leaving one long sleep block.",
            ]
        )
    lines.extend(["", "────────────────────────────────────────"])
    return "\n".join(lines)


def prompt_time(label: str) -> str:
    while True:
        value = input(label).strip()
        try:
            parse_time(value)
            return value
        except ValueError as exc:
            print(f"Invalid time: {exc}.")


def interactive_inputs() -> tuple[int, str]:
    print("Night Shift Sleep Scheduler")
    print("---------------------------")
    while True:
        try:
            people = int(input("How many people are on shift (2-5)? ").strip())
            online_groups(people)
            break
        except (ValueError, TypeError):
            print("Please enter a whole number from 2 to 5.")
    start = prompt_time("Shift start (HH:MM): ")
    return people, start


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="night-shift",
        description="Build a fair, copyable night-shift sleep schedule."
    )
    parser.add_argument("-p", "--people", type=int, help="number of people (2-5)")
    parser.add_argument("-s", "--start", help="shift start, HH:MM")
    args = parser.parse_args(argv)

    supplied = (args.people, args.start)
    if all(value is None for value in supplied):
        people, start = interactive_inputs()
    elif any(value is None for value in supplied):
        parser.error("--people and --start must be supplied together")
    else:
        people, start = args.people, args.start

    try:
        print()
        print(build_schedule(people, start))
    except ValueError as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
