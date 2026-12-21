# CLI Reference

Global option: `--db PATH` (JSON database; omit for a throwaway session).

| Command | Purpose |
|---|---|
| `add-user --id --name --age --sex --height-cm --weight-kg [--activity]` | Create user |
| `add-workout --user --date --type --minutes [--distance-km --calories --avg-heart-rate]` | Log workout |
| `add-meal --user --date --name --calories [--protein-g --carbs-g --fat-g --water-ml]` | Log meal |
| `add-sleep --user --date --hours [--quality]` | Log sleep |
| `add-body --user --date --weight-kg [--steps --body-fat-pct]` | Log body metric |
| `add-goal --user --kind --target [--deadline]` | Add goal |
| `summary / achievements / recommendations / profile / workouts --user` | JSON queries |
| `report --user [--format text\|markdown\|json\|csv]` | Rendered report |
| `users` | List users |
| `export [--user]` | JSON export, or workout CSV for one user |

Exit codes: `0` success, `1` domain/validation error, `2` usage error.
