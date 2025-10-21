# Disk Scheduling CLI

Organized project for classic disk scheduling algorithms with a clear structure:

- `src/disk_scheduler_cli.py` – CLI program implementing FCFS, SSTF (SJF), SCAN, C-SCAN, LOOK, C-LOOK
- `docs/README.md` – this documentation
- `logs/previous_runs.log` – accumulated results from previous executions

## Requirements

- Python 3.8+

On Windows you can invoke Python with `python` or `py` depending on your setup.

## Usage

Run the CLI from the project root (the folder containing `src/`):

```powershell
python src/disk_scheduler_cli.py <algorithm> --requests <list> --head <int> [--direction <left|right>] [--max-cyl <int>] [--no-log]
```

- `algorithm` one of: `fcfs`, `sstf` (alias `sjf`), `scan`, `c-scan` (alias `cscan`), `look`, `c-look` (alias `clook`), `all` (run all algorithms)
- `--requests` comma- or space-separated integers (within `[0, max-cyl-1]`)
- `--head` initial head position
- `--direction` initial sweep direction for directional algorithms (default: `right`)
- `--max-cyl` total number of cylinders (range is `0..max-1`, default: `200`)
- `--no-log` do not append to `logs/previous_runs.log` for this run

### Examples

```powershell
python src/disk_scheduler_cli.py fcfs --requests "55,58,39,18,90" --head 50 --max-cyl 200
python src/disk_scheduler_cli.py sstf --requests "55 58 39 18 90" --head 50 --max-cyl 200
python src/disk_scheduler_cli.py sjf --requests 55,58,39,18,90 --head 50 --max-cyl 200
python src/disk_scheduler_cli.py scan --requests 176,79,34,60,92,11,41,114 --head 50 --direction right --max-cyl 200
python src/disk_scheduler_cli.py c-scan --requests 176,79,34,60,92,11,41,114 --head 50 --direction right --max-cyl 200
python src/disk_scheduler_cli.py look --requests 176,79,34,60,92,11,41,114 --head 50 --direction left --max-cyl 200
python src/disk_scheduler_cli.py c-look --requests 176,79,34,60,92,11,41,114 --head 50 --direction left --max-cyl 200
python src/disk_scheduler_cli.py all --requests 176,79,34,60,92,11,41,114 --head 50 --direction right --max-cyl 200
```

## Algorithms

- FCFS: Service in the given order.
- SSTF (SJF alias): Always service the closest next request to minimize immediate seek.
- SCAN (Elevator): Move in one direction servicing requests until the end (0 or `max-1`), then reverse.
- C-SCAN: Move in one direction to the end, jump to the other end, continue in the same direction (circular). The jump is counted in total movement.
- LOOK: Like SCAN, but reverses at the furthest request rather than going to the physical end.
- C-LOOK: Like C-SCAN, but jumps between extremal requests without going to the physical ends.

## Output

For each run, the program prints:

- Algorithm
- Head start
- Direction
- Max cylinders
- Requests
- Service order
- Total head movement
- Average seek (total / number of requests)

Results are appended to `logs/previous_runs.log` by default. Use `--no-log` to skip logging.

## Notes

- All requests and the head position must be within `[0, max-cyl-1]`.
- Direction is only used for SCAN/C-SCAN/LOOK/C-LOOK; it is accepted but not meaningful for FCFS/SSTF.
