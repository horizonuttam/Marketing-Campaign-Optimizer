"""Command-line entrypoint for media-selection optimisation.

Runs the optimisation from a media-variables file and writes results.
"""
from __future__ import annotations
import argparse
from .data import load_media_data
from .model import optimize_media_selection


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Run public campaign media optimisation")
    parser.add_argument("--input", "-i", default="media_data.csv",
                        help="Media variables file (CSV or Excel)")
    parser.add_argument("--budget", "-b", type=float, default=40000.0,
                        help="Maximum total budget (max 100000)")
    parser.add_argument("--people-to-target", "-p", type=float, default=500000.0,
                        help="Minimum number of people to reach (max 2000000)")
    parser.add_argument("--output", "-o", default="selection.csv",
                        help="Output CSV path for the selected media")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    df = load_media_data(args.input)
    res = optimize_media_selection(df, args.budget, args.people_to_target)
    res.to_csv(args.output, index=False)

    selected = res[res["selected"] == 1]
    total_cost = selected["unit_cost"].sum()
    total_reach = selected["reach_achieved"].sum()
    objective = res["quality_value"].sum()

    print(f"Wrote media selection to {args.output}")
    print(f"Selected media: {', '.join(selected['media_type'])}")
    print(f"Total cost: €{total_cost:,.0f} (budget €{args.budget:,.0f})")
    print(f"People reached: {total_reach:,.0f} (target {args.people_to_target:,.0f})")
    print(f"Perception-quality weighted reach (objective): {objective:,.0f}")


if __name__ == "__main__":
    main()
