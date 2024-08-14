import csv, json, argparse
from collections import defaultdict
from .solver import Case, experiment


def load(path):
    groups = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as file:
        rows = csv.reader(file, strict=True)
        if next(rows, None) != "queue score fault minutes miss alarm".split():
            raise ValueError("wrong header")
        for name, score, fault, minutes, miss, alarm in rows:
            if not name.strip():
                raise ValueError("missing queue")
            groups[name].append(
                Case(float(score), int(fault), int(minutes), int(miss), int(alarm))
            )
    return dict(groups)


def main():
    p = argparse.ArgumentParser(
        description="Allocate inspection time across scored queues"
    )
    p.add_argument("validation")
    p.add_argument("later")
    p.add_argument("--minutes", type=int, required=True)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    try:
        result = experiment(load(args.validation), load(args.later), args.minutes)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print("Budget curve (minutes, loss)")
            for row in result["frontier"]:
                print(row["minutes"], row["loss"])
            for method in ("by_queue", "shared"):
                print("\n" + method)
                for name, q in result[method]["validation"]["queues"].items():
                    print(
                        name,
                        "cutoff",
                        q["cutoff"] if q["cutoff"] is not None else "off",
                    )
                for period, r in result[method].items():
                    print(
                        period,
                        "loss",
                        r["loss"],
                        "minutes",
                        r["minutes"],
                        "overrun",
                        r["overrun"],
                    )
    except (OSError, csv.Error, ValueError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
