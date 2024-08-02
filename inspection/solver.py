from dataclasses import dataclass, asdict
from itertools import groupby
from math import isfinite


@dataclass(frozen=True)
class Case:
    score: float
    fault: int
    minutes: int
    miss: int
    alarm: int

    def __post_init__(self):
        if not isfinite(self.score) or self.fault not in (0, 1):
            raise ValueError("invalid score or outcome")
        if (
            any(
                type(n) is not int or n < 0
                for n in (self.minutes, self.miss, self.alarm)
            )
            or not self.minutes
        ):
            raise ValueError("use positive duration and nonnegative integer costs")


@dataclass(frozen=True)
class Point:
    cutoff: float | None
    minutes: int
    loss: int
    missed: int
    false_alarms: int
    inspected: int


def choices(rows):
    """Start with no inspections. Move every tied block as one decision."""
    rows = sorted(rows, key=lambda x: -x.score)
    loss = sum(r.miss * r.fault for r in rows)
    missed = sum(r.fault for r in rows)
    minutes = alerts = alarms = 0
    yield Point(None, minutes, loss, missed, alarms, alerts)
    for score, block in groupby(rows, lambda r: r.score):
        for row in block:
            minutes += row.minutes
            alerts += 1
            loss += -row.miss if row.fault else row.alarm
            alarms += 1 - row.fault
            missed -= row.fault
        yield Point(score, minutes, loss, missed, alarms, alerts)


def frontier(queues, budget):
    """Multiple-choice knapsack with dominance pruning at every stage."""
    if type(budget) is not int or budget < 0 or not queues:
        raise ValueError("expected queues and a nonnegative budget")
    plans = {0: (0, {})}
    for name, rows in sorted(queues.items()):
        if not rows:
            raise ValueError("empty queue")
        candidates = {}
        for point in choices(rows):
            if point.minutes > budget:
                break
            for used, (loss, prior) in plans.items():
                minutes = used + point.minutes
                value = loss + point.loss
                if minutes <= budget and (
                    minutes not in candidates or candidates[minutes][0] > value
                ):
                    candidates[minutes] = (value, {**prior, name: point})
        plans = {}
        best = None
        for time, (value, plan) in sorted(candidates.items()):
            if best is None or value < best:
                plans[time] = (value, plan)
                best = value
    return plans


def summarize(plan, budget):
    minutes = sum(p.minutes for p in plan.values())
    return dict(
        minutes=minutes,
        overrun=max(0, minutes - budget),
        loss=sum(p.loss for p in plan.values()),
        queues={name: asdict(p) for name, p in plan.items()},
    )


def replay(rows, cutoff):
    chosen = [x for x in rows if cutoff is not None and x.score >= cutoff]
    false = [x for x in chosen if not x.fault]
    missed = [x for x in rows if x.fault and (cutoff is None or x.score < cutoff)]
    return Point(
        cutoff,
        sum(x.minutes for x in chosen),
        sum(x.miss for x in missed) + sum(x.alarm for x in false),
        len(missed),
        len(false),
        len(chosen),
    )


def experiment(tune, later, budget):
    if set(tune) != set(later):
        raise ValueError("queue names differ across periods")
    plans = frontier(tune, budget)
    selected = plans[max(plans)][1]
    combined = [x for group in tune.values() for x in group]
    global_point = min(
        (p for p in choices(combined) if p.minutes <= budget),
        key=lambda p: (p.loss, p.minutes),
    )
    shared = {k: replay(rows, global_point.cutoff) for k, rows in tune.items()}

    def compare(policy):
        after = {k: replay(later[k], point.cutoff) for k, point in policy.items()}
        return dict(
            validation=summarize(policy, budget), later=summarize(after, budget)
        )

    return dict(
        minutes_available=budget,
        by_queue=compare(selected),
        shared=compare(shared),
        frontier=[dict(minutes=m, loss=v) for m, (v, _) in plans.items()],
    )
