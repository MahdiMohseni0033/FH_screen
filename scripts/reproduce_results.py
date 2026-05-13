"""Run a compact reproducibility workflow.

This script intentionally uses the default config. Full reproduction of thesis
figures requires confirming the original data inputs and widget-entered economics.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fh_screener.config import ModelConfig
from fh_screener.io import save_population, save_results
from fh_screener.population import simulate_population, stabilised_snapshot
from fh_screener.screening import FAMCAT2Screening, UniversalChildScreening, run_screening_simulation
from fh_screener.validation import validation_report


def main() -> None:
    config = ModelConfig.from_file("configs/default.yaml")
    output_dir = Path("outputs/reproduced")
    output_dir.mkdir(parents=True, exist_ok=True)
    population = simulate_population(config)
    snapshot = stabilised_snapshot(population, config)
    save_population(population, output_dir / "population.csv")
    save_population(snapshot, output_dir / "population_snapshot.csv")
    save_results(run_screening_simulation(population, UniversalChildScreening(), config), output_dir / "universal_child.csv")
    save_results(run_screening_simulation(population, FAMCAT2Screening(), config), output_dir / "famcat2.csv")
    (output_dir / "validation_report.md").write_text(
        validation_report(population, config.screening.screening_start_year)
    )
    print(f"Wrote outputs to {output_dir}")


if __name__ == "__main__":
    main()
