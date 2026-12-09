"""Read reference and simulator results without depending on row order."""

from pathlib import Path


def read_schedule(path):
    header, *rows = Path(path).read_text(encoding="utf-8").splitlines()
    # Original fixtures use "cost N" and the simulator writes "cost: N".
    label, value = header.split()
    if label not in {"cost", "cost:"}:
        raise ValueError(f"Invalid cost header in {path}")
    delays = {}
    for row in rows:
        job, delay = row.split(",")
        if not job or job in delays:
            raise ValueError(f"Missing or duplicate job ID {job!r} in {path}")
        delays[job] = int(delay)
    return int(value), delays
