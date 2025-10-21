#!/usr/bin/env python3
import argparse
import sys
from datetime import datetime
from typing import List, Tuple

RESULTS_LOG = "results.log"

# ---------- Algorithms ----------

def fcfs(requests: List[int], head: int) -> Tuple[List[int], int]:
    order = []
    total = 0
    current = head
    for r in requests:
        total += abs(current - r)
        order.append(r)
        current = r
    return order, total


def sstf(requests: List[int], head: int) -> Tuple[List[int], int]:
    remaining = requests[:]
    order = []
    total = 0
    current = head
    while remaining:
        # pick closest
        closest = min(remaining, key=lambda x: abs(x - current))
        total += abs(current - closest)
        order.append(closest)
        current = closest
        remaining.remove(closest)
    return order, total


def scan(requests: List[int], head: int, direction: str, max_cyl: int) -> Tuple[List[int], int]:
    left = sorted([r for r in requests if r < head], reverse=True)
    right = sorted([r for r in requests if r >= head])
    order = []
    total = 0
    current = head

    if direction == "left":
        # Go left to 0, then to right
        for r in left:
            total += abs(current - r)
            order.append(r)
            current = r
        # if we didn't end at 0, go to 0 turn-around
        if current != 0:
            total += abs(current - 0)
            current = 0
        for r in right:
            total += abs(current - r)
            order.append(r)
            current = r
    else:
        # Go right to max-1, then to left
        for r in right:
            total += abs(current - r)
            order.append(r)
            current = r
        if current != max_cyl - 1:
            total += abs((max_cyl - 1) - current)
            current = max_cyl - 1
        for r in left:
            total += abs(current - r)
            order.append(r)
            current = r
    return order, total


def c_scan(requests: List[int], head: int, direction: str, max_cyl: int) -> Tuple[List[int], int]:
    left = sorted([r for r in requests if r < head])
    right = sorted([r for r in requests if r >= head])
    order = []
    total = 0
    current = head

    if direction == "left":
        # Service leftwards down to 0, jump to max-1, continue left list from end
        for r in sorted([r for r in requests if r < head], reverse=True):
            total += abs(current - r)
            order.append(r)
            current = r
        if current != 0:
            total += abs(current - 0)
            current = 0
        # circular jump to end (no service during jump)
        if max_cyl > 0:
            total += (max_cyl - 1) - current
            current = max_cyl - 1
        for r in sorted([r for r in requests if r >= head], reverse=True):
            total += abs(current - r)
            order.append(r)
            current = r
    else:
        # rightwards to max-1, jump to 0, continue right list from start
        for r in right:
            total += abs(current - r)
            order.append(r)
            current = r
        if current != max_cyl - 1:
            total += abs((max_cyl - 1) - current)
            current = max_cyl - 1
        # circular jump to start
        if current != 0:
            total += current - 0
            current = 0
        for r in left:
            total += abs(current - r)
            order.append(r)
            current = r
    return order, total


def look(requests: List[int], head: int, direction: str) -> Tuple[List[int], int]:
    left = sorted([r for r in requests if r < head], reverse=True)
    right = sorted([r for r in requests if r >= head])
    order = []
    total = 0
    current = head

    if direction == "left":
        for r in left:
            total += abs(current - r)
            order.append(r)
            current = r
        for r in right:
            total += abs(current - r)
            order.append(r)
            current = r
    else:
        for r in right:
            total += abs(current - r)
            order.append(r)
            current = r
        for r in left:
            total += abs(current - r)
            order.append(r)
            current = r
    return order, total


def c_look(requests: List[int], head: int, direction: str) -> Tuple[List[int], int]:
    left = sorted([r for r in requests if r < head])
    right = sorted([r for r in requests if r >= head])
    order = []
    total = 0
    current = head

    if direction == "left":
        for r in sorted([r for r in requests if r < head], reverse=True):
            total += abs(current - r)
            order.append(r)
            current = r
        # jump to far right request (no service during jump)
        if right:
            total += abs(current - right[-1])
            current = right[-1]
        for r in sorted([r for r in requests if r >= head], reverse=True):
            total += abs(current - r)
            order.append(r)
            current = r
    else:
        for r in right:
            total += abs(current - r)
            order.append(r)
            current = r
        if left:
            total += abs(current - left[0])
            current = left[0]
        for r in left:
            total += abs(current - r)
            order.append(r)
            current = r
    return order, total

# ---------- Helpers ----------

def parse_requests(req_str: str) -> List[int]:
    try:
        if "," in req_str:
            parts = req_str.split(",")
        else:
            parts = req_str.split()
        values = [int(p.strip()) for p in parts if p.strip() != ""]
        return values
    except ValueError:
        raise argparse.ArgumentTypeError("requests must be a list of integers, e.g. '55,58,39,18,90'")


def validate_requests(requests: List[int], max_cyl: int):
    if max_cyl <= 0:
        raise ValueError("max-cyl must be > 0")
    for r in requests:
        if r < 0 or r >= max_cyl:
            raise ValueError(f"request {r} out of range [0, {max_cyl - 1}]")


def run_algorithm(algorithm: str, requests: List[int], head: int, direction: str, max_cyl: int):
    algorithm = algorithm.lower()
    if algorithm in ("fcfs",):
        order, total = fcfs(requests, head)
    elif algorithm in ("sstf", "sjf"):
        order, total = sstf(requests, head)
    elif algorithm == "scan":
        order, total = scan(requests, head, direction, max_cyl)
    elif algorithm in ("c-scan", "cscan", "c_scan"):
        order, total = c_scan(requests, head, direction, max_cyl)
    elif algorithm == "look":
        order, total = look(requests, head, direction)
    elif algorithm in ("c-look", "clook", "c_look"):
        order, total = c_look(requests, head, direction)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")

    return {
        "algorithm": algorithm,
        "head_start": head,
        "direction": direction,
        "max_cyl": max_cyl,
        "requests": requests,
        "service_order": order,
        "total_head_movement": total,
        "average_seek": (total / len(requests)) if requests else 0.0,
    }


def log_result(entry: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(RESULTS_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}]\n")
        f.write(entry.rstrip() + "\n")
        f.write("-" * 60 + "\n")


# ---------- CLI ----------

def build_parser():
    p = argparse.ArgumentParser(
        description="Disk Scheduling CLI: FCFS, SSTF(SJF), SCAN, C-SCAN, LOOK, C-LOOK",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument(
        "algorithm",
        help="Algorithm to run",
        choices=["fcfs", "sstf", "sjf", "scan", "c-scan", "cscan", "look", "c-look", "clook"],
    )
    p.add_argument("--requests", "-r", required=True, type=str, help="I/O requests, comma or space separated, e.g. '55,58,39,18,90'")
    p.add_argument("--head", "-H", required=True, type=int, help="Initial head position")
    p.add_argument("--direction", "-d", choices=["left", "right"], default="right", help="Initial head sweep direction where applicable")
    p.add_argument("--max-cyl", "-m", type=int, default=200, help="Total number of cylinders (range 0..max-1)")
    p.add_argument("--no-log", action="store_true", help="Do not append this run to results.log")
    return p


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    parser = build_parser()
    args = parser.parse_args(argv)

    requests = parse_requests(args.requests)
    validate_requests(requests + [args.head], args.max_cyl)

    result = run_algorithm(args.algorithm, requests, args.head, args.direction, args.max_cyl)

    # Pretty print
    print("Algorithm:", result["algorithm"]) 
    print("Head start:", result["head_start"]) 
    print("Direction:", result["direction"]) 
    print("Max cylinders:", result["max_cyl"]) 
    print("Requests:", ", ".join(map(str, result["requests"])))
    print("Service order:", " -> ".join(map(str, result["service_order"])))
    print("Total head movement:", result["total_head_movement"]) 
    print("Average seek:", f"{result['average_seek']:.2f}")

    # Log
    if not args.no_log:
        cmdline = "python disk_scheduler.py " + " ".join(map(lambda s: s if " " not in s else f'"{s}"', sys.argv[1:]))
        entry = (
            cmdline
            + "\n"
            + f"Algorithm: {result['algorithm']}\n"
            + f"Head start: {result['head_start']}\n"
            + f"Direction: {result['direction']}\n"
            + f"Max cylinders: {result['max_cyl']}\n"
            + f"Requests: {', '.join(map(str, result['requests']))}\n"
            + f"Service order: {' -> '.join(map(str, result['service_order']))}\n"
            + f"Total head movement: {result['total_head_movement']}\n"
            + f"Average seek: {result['average_seek']:.2f}"
        )
        try:
            log_result(entry)
        except Exception as e:
            print(f"Warning: failed to write log ({e})", file=sys.stderr)


if __name__ == "__main__":
    main()
