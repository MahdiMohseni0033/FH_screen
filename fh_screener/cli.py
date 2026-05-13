"""Command-line entry points used by scripts."""

from __future__ import annotations

import argparse
from pathlib import Path

from fh_screener.config import ModelConfig
from fh_screener.io import load_population, save_population, save_results
from fh_screener.population import simulate_population, stabilised_snapshot
from fh_screener.screening import run_screening_simulation
from fh_screener.simulation import build_strategy
from fh_screener.validation import validation_report


def run_population_cli(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--output", default="outputs/population.csv")
    parser.add_argument("--snapshot-output", default=None)
    args = parser.parse_args(argv)
    config = ModelConfig.from_file(args.config)
    population = simulate_population(config)
    save_population(population, args.output)
    if args.snapshot_output:
        save_population(stabilised_snapshot(population, config), args.snapshot_output)
    print(f"Wrote {len(population)} records to {args.output}")


def run_screening_cli(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--population", required=True)
    parser.add_argument("--strategy", choices=["universal_child", "famcat2"], required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    config = ModelConfig.from_file(args.config)
    population = load_population(args.population)
    strategy = build_strategy(args.strategy, config)
    results = run_screening_simulation(population, strategy, config)
    save_results(results, args.output)
    print(f"Wrote screening results to {args.output}")


def run_validation_cli(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--population", required=True)
    parser.add_argument("--output", default="outputs/validation_report.md")
    parser.add_argument("--year", type=int, default=None)
    args = parser.parse_args(argv)
    report = validation_report(load_population(args.population), args.year)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report)
    print(f"Wrote validation report to {output}")
