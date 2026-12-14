"""AI Music Practice Scheduler.

Builds a balanced daily practice plan from skill level, available minutes,
weak areas and an upcoming performance date. Pure standard library.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta


@dataclass
class SkillArea:
    name: str
    level: int          # 1 (weak) .. 10 (strong)
    importance: int     # 1 .. 5
    last_practised_days_ago: int = 0

    @property
    def priority(self) -> float:
        weakness = 11 - self.level
        staleness = min(self.last_practised_days_ago, 14) * 0.4
        return weakness * self.importance + staleness


@dataclass
class Block:
    title: str
    minutes: int
    focus: str
    tip: str


WARMUPS = {
    "piano": "Five-finger patterns and slow Hanon-style exercises, hands apart then together.",
    "guitar": "Chromatic spider exercise and gentle finger stretches.",
    "violin": "Long open-string bows, listening for a steady tone.",
    "vocals": "Lip trills and humming scales within a comfortable range.",
    "tabla": "Slow theka cycles, keeping bols crisp and even.",
}

TIPS = [
    "Use a metronome and raise tempo only after three clean repetitions.",
    "Record one take and note exactly one thing to fix next time.",
    "Practise the hardest two bars first, not from the beginning.",
    "Slow practice with full attention beats fast, sloppy repetitions.",
]


def build_plan(instrument: str, minutes: int, areas: list[SkillArea],
               days_to_performance: int | None = None) -> list[Block]:
    if minutes < 15:
        raise ValueError("A useful session needs at least 15 minutes.")
    if not areas:
        raise ValueError("Add at least one skill area.")
    blocks: list[Block] = []
    warmup = max(5, round(minutes * 0.12))
    blocks.append(Block("Warm-up", warmup, instrument.title(),
                        WARMUPS.get(instrument.lower(), "Gentle warm-up exercises.")))
    review = max(5, round(minutes * 0.15)) if days_to_performance is not None else 0
    remaining = minutes - warmup - review

    ranked = sorted(areas, key=lambda a: a.priority, reverse=True)
    total_priority = sum(a.priority for a in ranked)
    allocated = 0
    for i, area in enumerate(ranked):
        if i == len(ranked) - 1:
            mins = remaining - allocated
        else:
            mins = max(5, round(remaining * area.priority / total_priority))
            mins = min(mins, remaining - allocated - 5 * (len(ranked) - i - 1))
        allocated += mins
        blocks.append(Block(area.name, mins, f"Level {area.level}/10",
                            TIPS[i % len(TIPS)]))
    if review:
        urgency = "full run-throughs, no stopping" if days_to_performance <= 7 \
            else "section work on performance pieces"
        blocks.append(Block("Performance preparation", review,
                            f"{days_to_performance} day(s) to performance", urgency.capitalize() + "."))
    return blocks


def weekly_rotation(areas: list[SkillArea], start: date) -> list[tuple[date, str]]:
    """Rotate the top focus each day so nothing is neglected all week."""
    ranked = sorted(areas, key=lambda a: a.priority, reverse=True)
    return [(start + timedelta(days=d), ranked[d % len(ranked)].name) for d in range(7)]


def main() -> None:
    areas = [
        SkillArea("Scales and arpeggios", level=5, importance=4, last_practised_days_ago=2),
        SkillArea("Sight reading", level=3, importance=5, last_practised_days_ago=6),
        SkillArea("Current song", level=7, importance=5, last_practised_days_ago=1),
        SkillArea("Ear training", level=4, importance=3, last_practised_days_ago=9),
        SkillArea("Rhythm and timing", level=6, importance=4, last_practised_days_ago=3),
    ]
    print("=== AI Music Practice Scheduler ===")
    print("Instrument: Piano | Session: 60 minutes | Performance in 10 days\n")
    plan = build_plan("piano", 60, areas, days_to_performance=10)
    clock = 0
    for block in plan:
        print(f"{clock:>3}-{clock + block.minutes:<3} min  {block.title:<28} ({block.focus})")
        print(f"           Tip: {block.tip}")
        clock += block.minutes
    print(f"\nTotal planned: {clock} minutes")
    print("\nWeekly top-focus rotation:")
    for day, focus in weekly_rotation(areas, date.today()):
        print(f"  {day:%a %d %b}: {focus}")


if __name__ == "__main__":
    main()
