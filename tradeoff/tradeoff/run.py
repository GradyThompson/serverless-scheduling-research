"""Run one scheduler from the project directory containing model_config/."""

import argparse
from pathlib import Path

from tradeoff.system.controller import Controller


def simulate(model_config: Path, job_set: str, startup_time: int, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    result = output_dir / f"{model_config.stem}_{job_set}.txt"
    controller = Controller(
        startup_duration=startup_time,
        model_config_file=str(model_config),
        jobs_file=str(Path("job_sets") / f"{job_set}.txt"),
        results_file=str(result),
    )
    controller.control_loop()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_name", help="Configuration name without .txt")
    parser.add_argument("job_set", help="Workload name without .txt")
    parser.add_argument("startup_time", type=int, help="Container startup duration")
    parser.add_argument("--output-dir", type=Path, default=Path("result_data"),
                        help="Destination (default result_data, overwrites matching files)")
    args = parser.parse_args()
    config = Path("model_config") / f"{args.model_name}.txt"
    print(simulate(config, args.job_set, args.startup_time, args.output_dir))


if __name__ == "__main__":
    main()
