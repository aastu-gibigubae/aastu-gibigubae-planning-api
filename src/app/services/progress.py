"""Progress calculation.

Implements the proposed progress method from SRS 4.11:
- completed = 100
- partial = recorded percentage
- not completed = 0
- cancelled = excluded from average
- not recorded = 0
"""

from __future__ import annotations

from collections.abc import Iterable

ResultTuple = tuple[str, int | None] | None


def calculate_progress(results: Iterable[ResultTuple]) -> int | None:
    scores: list[int] = []
    for result in results:
        if result is None:
            scores.append(0)
            continue

        status, percentage = result
        if status == "cancelled":
            continue
        if status == "completed":
            scores.append(100)
        elif status == "partial":
            scores.append(int(percentage or 0))
        else:
            scores.append(0)

    if not scores:
        return None
    return int((sum(scores) / len(scores)) + 0.5)
