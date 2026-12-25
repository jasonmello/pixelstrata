#!/usr/bin/env python3
"""Simulate drop rates, risky choices and game economies (standard library only).

  balance_sim.py drop --chance 0.02 --pity 80 --per-hour 12
  balance_sim.py choice 0.70:10 0.25:0 0.05:-5 --times 20
  balance_sim.py economy economy.json --sensitivity quests

Results are repeatable: the same --seed gives the same numbers. The economy.json format is in
references/balance.md.
"""
import argparse
import json
import math
import random
import sys

STEP = 0.25  # hours simulated at a time in `economy`
CHANGES = (-20, -10, 0, 10, 20)  # percent, used by --sensitivity


def percentile(ordered, q):
    """Nearest-rank percentile of a sorted list."""
    return ordered[max(0, math.ceil(q / 100 * len(ordered)) - 1)]


def fmt(value, unit=""):
    if math.isinf(value):
        return "never"
    return f"{value:,.1f}".rstrip("0").rstrip(".") + unit


def table(header, rows):
    rows = [header] + rows
    widths = [max(len(r[i]) for r in rows) for i in range(len(header))]
    for row in rows:
        print("  ".join([row[0].ljust(widths[0])] + [c.rjust(w) for c, w in zip(row[1:], widths[1:])]))


# --- drop -----------------------------------------------------------------------------------

def attempts_for(rng, chance, pity, copies):
    total = 0
    for _ in range(copies):
        if chance >= 1:
            n = 1
        else:
            n = max(1, math.ceil(math.log(1 - rng.random()) / math.log(1 - chance)))
        total += min(n, pity) if pity else n
    return total


def run_drop(args):
    if not 0 < args.chance <= 1:
        sys.exit("error: --chance must be above 0 and at most 1 (2% is 0.02)")
    rows = []
    for change in CHANGES if args.sensitivity else (0,):
        chance = min(1, args.chance * (1 + change / 100))
        rng = random.Random(args.seed)
        got = sorted(attempts_for(rng, chance, args.pity, args.copies) for _ in range(args.runs))
        stats = [sum(got) / len(got)] + [percentile(got, q) for q in (5, 50, 95, 99)]
        rows.append([f"{chance * 100:.4g}%"] + [fmt(s) for s in stats])
        if args.per_hour:
            rows.append(["  in hours"] + [fmt(s / args.per_hour) for s in stats])
    print(f"Attempts to get {args.copies} drop(s), {args.runs:,} players, "
          f"pity {args.pity or 'none'}\n")
    table(["chance", "mean", "lucky 5%", "median", "unlucky 5%", "unlucky 1%"], rows)


# --- choice ---------------------------------------------------------------------------------

def parse_outcome(text):
    try:
        chance, value = (float(x) for x in text.split(":"))
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not chance:value, e.g. 0.7:10")
    if not 0 <= chance <= 1:
        raise argparse.ArgumentTypeError(f"chance in '{text}' must be between 0 and 1")
    return chance, value


def run_choice(args):
    chances = [c for c, _ in args.outcomes]
    values = [v for _, v in args.outcomes]
    if abs(sum(chances) - 1) > 1e-6:
        sys.exit(f"error: chances add up to {sum(chances):g}, expected 1")
    ev = sum(c * v for c, v in args.outcomes)
    rng = random.Random(args.seed)
    totals = sorted(sum(rng.choices(values, chances, k=args.times)) for _ in range(args.runs))
    print(f"Expected value per try: {ev:+.4g}")
    print(f"After {args.times} tries, {args.runs:,} players:\n")
    table(["", "unlucky 5%", "median", "lucky 5%", "end below 0"],
          [["total"] + [fmt(percentile(totals, q)) for q in (5, 50, 95)]
           + [f"{100 * sum(t < 0 for t in totals) / len(totals):.1f}%"]])


# --- economy --------------------------------------------------------------------------------

def load_economy(path):
    try:
        with open(path, encoding="utf-8") as f:
            eco = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"error: cannot read {path}: {e}")
    try:
        if not (eco["hours"] > 0 and eco["profiles"] and eco["faucets"] and eco["goals"]):
            sys.exit("error: hours, profiles, faucets and goals must not be empty")
        for flow in eco["faucets"] + eco.setdefault("sinks", []):
            flow["name"], flow["amount"], flow["per_hour"]
            if not 0 <= flow.get("chance", 1) <= 1:
                sys.exit(f"error: chance of '{flow['name']}' must be between 0 and 1")
        for goal in eco["goals"]:
            goal["name"], goal["cost"]
        for profile in eco["profiles"].values():
            profile["hours_per_day"], profile["income"]
    except (KeyError, TypeError, AttributeError) as e:
        sys.exit(f"error: {path} is missing or has a wrong field: {e} (see references/balance.md)")
    names = [x["name"] for x in eco["faucets"] + eco["sinks"] + eco["goals"]]
    if len(names) != len(set(names)):
        sys.exit("error: faucet, sink and goal names must be unique")
    return eco


def flow_total(rng, flow, step):
    """Currency moved by one faucet or sink in this step."""
    per_step = flow["per_hour"] * STEP
    # Whole events due in this step, so 1 per hour happens once every four steps.
    events = math.floor(per_step * (step + 1) + 1e-9) - math.floor(per_step * step + 1e-9)
    chance = flow.get("chance", 1)
    if chance < 1:
        events = sum(rng.random() < chance for _ in range(events))
    return events * flow["amount"]


def play(rng, eco, profile):
    """One player. Returns hours to each goal, final wallet and share of time unable to pay."""
    wallet, broke, bought = 0.0, 0, []
    steps = math.ceil(eco["hours"] / STEP)
    for step in range(steps):
        wallet += profile["income"] * sum(flow_total(rng, f, step) for f in eco["faucets"])
        wallet -= sum(flow_total(rng, s, step) for s in eco["sinks"])
        if wallet < 0:
            wallet, broke = 0.0, broke + 1
        while len(bought) < len(eco["goals"]) and wallet >= eco["goals"][len(bought)]["cost"]:
            wallet -= eco["goals"][len(bought)]["cost"]
            bought.append((step + 1) * STEP)
    return bought + [math.inf] * (len(eco["goals"]) - len(bought)), wallet, broke / steps


def simulate(eco, profile, runs, seed):
    rng = random.Random(seed)
    players = [play(rng, eco, profile) for _ in range(runs)]
    return ([sorted(p[0][i] for p in players) for i in range(len(eco["goals"]))],
            sorted(p[1] for p in players), sum(p[2] for p in players) / runs)


def scaled(eco, name, change):
    eco = json.loads(json.dumps(eco))
    for item in eco["faucets"] + eco["sinks"] + eco["goals"]:
        if item["name"] == name:
            key = "cost" if "cost" in item else "amount"
            item[key] *= 1 + change / 100
            return eco
    sys.exit(f"error: no faucet, sink or goal named '{name}'")


def run_economy(args):
    eco = load_economy(args.file)
    if args.sensitivity:
        last = eco["goals"][-1]["name"]
        print(f"Median hours to '{last}' when '{args.sensitivity}' changes, "
              f"{args.runs:,} players each\n")
        variants = [scaled(eco, args.sensitivity, c) for c in CHANGES]
        table(["profile"] + [f"{c:+d}%" if c else "now" for c in CHANGES],
              [[name] + [fmt(percentile(simulate(v, p, args.runs, args.seed)[0][-1], 50), "h")
                         for v in variants] for name, p in eco["profiles"].items()])
        return
    print(f"{eco['hours']:g} hours of play, {args.runs:,} players per profile")
    for name, profile in eco["profiles"].items():
        goals, wallet, broke = simulate(eco, profile, args.runs, args.seed)
        print(f"\n{name}: ends with {fmt(percentile(wallet, 50))} unspent (median), "
              f"cannot pay a sink {broke * 100:.0f}% of the time")
        rows, previous = [], 0.0
        for goal, hours in zip(eco["goals"], goals):
            median = percentile(hours, 50)
            wait = median - previous if math.isfinite(median) else math.inf
            rows.append([goal["name"], fmt(percentile(hours, 5), "h"), fmt(median, "h"),
                         fmt(percentile(hours, 95), "h"), fmt(wait, "h"),
                         fmt(median / profile["hours_per_day"], "d")])
            previous = median
        table(["goal", "lucky 5%", "median", "unlucky 5%", "wait", "days"], rows)


def positive(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("drop", help="attempts needed to get a random drop")
    p.add_argument("--chance", type=float, required=True, help="per attempt, 0.02 = 2%%")
    p.add_argument("--pity", type=positive, help="guaranteed on this attempt")
    p.add_argument("--copies", type=positive, default=1)
    p.add_argument("--per-hour", type=float, help="attempts per hour, to show hours too")
    p.add_argument("--sensitivity", action="store_true", help="also try the chance at -20..+20%%")
    p.set_defaults(func=run_drop, default_runs=100_000)

    p = sub.add_parser("choice", help="expected value and spread of a gamble")
    p.add_argument("outcomes", nargs="+", type=parse_outcome, metavar="chance:value")
    p.add_argument("--times", type=positive, default=1, help="tries per player")
    p.set_defaults(func=run_choice, default_runs=10_000)

    p = sub.add_parser("economy", help="hours to each purchase, per player profile")
    p.add_argument("file")
    p.add_argument("--sensitivity", metavar="NAME", help="change one faucet, sink or goal by -20..+20%%")
    p.set_defaults(func=run_economy, default_runs=2_000)

    for p in sub.choices.values():
        p.add_argument("--runs", type=positive, help="simulated players")
        p.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    args.runs = args.runs or args.default_runs
    if getattr(args, "per_hour", None) is not None and args.per_hour <= 0:
        parser.error("--per-hour must be above 0")
    args.func(args)


if __name__ == "__main__":
    main()
