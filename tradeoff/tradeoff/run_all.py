"""Run every scheduler configuration, including the saved PPO models."""

import argparse
from pathlib import Path

from tradeoff.run import simulate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job_set", help="Workload name without .txt")
    parser.add_argument("startup_time", type=int, help="Container startup duration")
    parser.add_argument("--output-dir", type=Path, default=Path("result_data"),
                        help="Destination (default result_data, overwrites matching files)")
    args = parser.parse_args()
    for config in sorted(Path("model_config").glob("*.txt")):
        print(simulate(config, args.job_set, args.startup_time, args.output_dir))


if __name__ == "__main__":
    main()
