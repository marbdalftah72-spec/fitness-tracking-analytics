"""Command-line interface: python3 -m fitness_analytics.cli ..."""
import argparse
import json
import sys

from .api import FitnessAPI
from .errors import FitnessError


def build_parser():
    parser = argparse.ArgumentParser(prog="fitness-analytics",
                                     description="Fitness Tracking Analytics CLI")
    parser.add_argument("--db", default=None, help="JSON database file (optional)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add-user")
    p.add_argument("--id", required=True); p.add_argument("--name", required=True)
    p.add_argument("--age", type=int, required=True)
    p.add_argument("--sex", required=True, choices=["female", "male", "other"])
    p.add_argument("--height-cm", type=float, required=True)
    p.add_argument("--weight-kg", type=float, required=True)
    p.add_argument("--activity", default="moderate")

    p = sub.add_parser("add-workout")
    p.add_argument("--user", required=True); p.add_argument("--date", required=True)
    p.add_argument("--type", required=True); p.add_argument("--minutes", type=float, required=True)
    p.add_argument("--distance-km", type=float, default=0.0)
    p.add_argument("--calories", type=float, default=0.0)
    p.add_argument("--avg-heart-rate", type=float, default=None)

    p = sub.add_parser("add-meal")
    p.add_argument("--user", required=True); p.add_argument("--date", required=True)
    p.add_argument("--name", required=True); p.add_argument("--calories", type=float, required=True)
    p.add_argument("--protein-g", type=float, default=0.0)
    p.add_argument("--carbs-g", type=float, default=0.0)
    p.add_argument("--fat-g", type=float, default=0.0)
    p.add_argument("--water-ml", type=float, default=0.0)

    p = sub.add_parser("add-sleep")
    p.add_argument("--user", required=True); p.add_argument("--date", required=True)
    p.add_argument("--hours", type=float, required=True)
    p.add_argument("--quality", type=int, default=3)

    p = sub.add_parser("add-body")
    p.add_argument("--user", required=True); p.add_argument("--date", required=True)
    p.add_argument("--weight-kg", type=float, required=True)
    p.add_argument("--steps", type=int, default=0)
    p.add_argument("--body-fat-pct", type=float, default=None)

    p = sub.add_parser("add-goal")
    p.add_argument("--user", required=True); p.add_argument("--kind", required=True)
    p.add_argument("--target", type=float, required=True)
    p.add_argument("--deadline", default="")

    for name in ("summary", "achievements", "recommendations", "profile", "workouts"):
        p = sub.add_parser(name); p.add_argument("--user", required=True)

    p = sub.add_parser("report")
    p.add_argument("--user", required=True)
    p.add_argument("--format", default="text", choices=["text", "markdown", "json", "csv"])

    sub.add_parser("users")
    p = sub.add_parser("export"); p.add_argument("--user", default=None)
    return parser


def main(argv=None, out=None):
    out = out or sys.stdout
    args = build_parser().parse_args(argv)
    api = FitnessAPI(db_path=args.db)
    try:
        if args.command == "add-user":
            result = api.create_user(args.id, args.name, args.age, args.sex,
                                     args.height_cm, args.weight_kg, args.activity)
        elif args.command == "add-workout":
            result = api.log_workout(args.user, args.date, args.type, args.minutes,
                                     distance_km=args.distance_km, calories=args.calories,
                                     avg_heart_rate=args.avg_heart_rate)
        elif args.command == "add-meal":
            result = api.log_meal(args.user, args.date, args.name, args.calories,
                                  protein_g=args.protein_g, carbs_g=args.carbs_g,
                                  fat_g=args.fat_g, water_ml=args.water_ml)
        elif args.command == "add-sleep":
            result = api.log_sleep(args.user, args.date, args.hours, quality=args.quality)
        elif args.command == "add-body":
            result = api.log_body_metric(args.user, args.date, args.weight_kg,
                                         steps=args.steps, body_fat_pct=args.body_fat_pct)
        elif args.command == "add-goal":
            result = api.add_goal(args.user, args.kind, args.target, args.deadline)
        elif args.command == "summary":
            result = api.summary(args.user)
        elif args.command == "achievements":
            result = api.achievements(args.user)
        elif args.command == "recommendations":
            result = api.recommendations(args.user)
        elif args.command == "profile":
            result = api.user_profile(args.user)
        elif args.command == "workouts":
            result = api.list_workouts(args.user)
        elif args.command == "users":
            result = api.list_users()
        elif args.command == "report":
            print(api.report(args.user, fmt=args.format), file=out)
            return 0
        elif args.command == "export":
            print(api.export_workouts_csv(args.user) if args.user else api.export_json(), file=out)
            return 0
        else:  # pragma: no cover
            return 2
    except FitnessError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True), file=out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
