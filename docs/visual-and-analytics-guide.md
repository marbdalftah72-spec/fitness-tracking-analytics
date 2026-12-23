# Visual and Analytics Guide

<p align="center">
  <img src="../assets/logo-analytics.svg" alt="Fitness Tracking Analytics logo" width="180">
</p>

<p align="center">
  <img src="../assets/banner.svg" alt="Fitness Tracking Analytics banner" width="900">
</p>

This guide is an additive companion to the existing documentation. It maps
each part of the platform to the signal it tracks and the output it produces,
so a reader can see the whole system before opening the module reference.

## Every area, with its mark

| Area | Mark | What it tracks | What it produces |
|---|---|---|---|
| Workouts | ![Workouts](https://img.shields.io/badge/Workouts-0F766E?style=flat-square&logo=python&logoColor=white) | Sessions, minutes, distance, calories | Totals, type breakdown, personal records |
| Nutrition | ![Nutrition](https://img.shields.io/badge/Nutrition-D97706?style=flat-square&logo=python&logoColor=white) | Meals, macros, hydration | Daily averages, energy balance, targets |
| Sleep | ![Sleep](https://img.shields.io/badge/Sleep-7C3AED?style=flat-square&logo=python&logoColor=white) | Hours, quality, consistency | Sleep debt and consistency score |
| Heart rate | ![Heart rate](https://img.shields.io/badge/Heart_Rate-E11D48?style=flat-square&logo=python&logoColor=white) | Samples and workout intensity | Zone distribution and training load |
| Goals | ![Goals](https://img.shields.io/badge/Goals-2563EB?style=flat-square&logo=python&logoColor=white) | Distance and habit targets | Progress and projection |
| Reports | ![Reports](https://img.shields.io/badge/Reports-334155?style=flat-square&logo=markdown&logoColor=white) | Every subsystem above | Text, Markdown, CSV and JSON reports |

## Architecture

<p align="center">
  <img src="../assets/architecture.svg" alt="Architecture at a glance" width="900">
</p>

Data enters through the CLI or the `FitnessAPI` facade, domain services apply
validation and calculations, analytics derives trends and correlations, and
reporting renders the same summary in four formats. Persistence is a single
JSON file; import and export move workouts as CSV and whole datasets as JSON.

## A one-week walkthrough

```bash
python3 examples/weekly_summary.py
```

The example seeds seven deterministic days — running, lunch, sleep and body
metrics — then prints sessions, minutes, distance, average sleep, the
consistency score and rule-based recommendations. Its totals are covered by
`tests/test_weekly_summary_example.py`.

## Reading the numbers honestly

- Consistency and streaks describe logged activity, not health outcomes.
- Recommendations are rule-based coaching suggestions from the summary data,
  not medical advice.
- Correlations need varied daily data; a perfectly regular week correctly
  reports a correlation of `0.0`.
