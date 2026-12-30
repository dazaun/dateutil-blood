#!/usr/bin/env python3
"""Compares this package with python-dateutil on the same inputs and lists every difference.

    python3 compare.py --original dateutil                       # all inputs, seed 1
    python3 compare.py --original dateutil --seed 7 --count 0.1  # another seed, a tenth of the inputs
    python3 compare.py --original dateutil --only parse          # one part: parse, iso or delta

It needs `blood` on the PATH, a checkout of python-dateutil for --original, and its dependency `six`.
The exit code is 0 when there is no difference outside the known ones.

The known differences are rules in tools/compare_original.py, each marked KNOWN and described in
README.md. No rule looks at a particular input.
"""
import argparse
import collections
import multiprocessing
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAM = os.path.join(HERE, ".blood-build", "compare")
CHUNK = 4000


def parse_arguments():
    options = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    options.add_argument("--seed", type=int, default=1)
    options.add_argument("--count", type=float, default=1.0, help="factor on the number of generated inputs")
    options.add_argument("--only", choices=["parse", "iso", "delta"])
    options.add_argument("--original", required=True, help="a checkout of python-dateutil")
    options.add_argument("--show", type=int, default=20, help="how many differences to print per part")
    options.add_argument("--jobs", type=int, default=os.cpu_count())
    return options.parse_args()


def run_program(lines):
    done = subprocess.run([PROGRAM], input="\n".join(lines) + "\n", capture_output=True, encoding="utf-8")
    if done.returncode != 0:
        raise SystemExit(f"the program stopped with {done.returncode}: {done.stderr[:2000]}")
    answers = done.stdout.split("\n")[:-1]
    if len(answers) != len(lines):
        raise SystemExit(f"{len(lines)} lines in, {len(answers)} lines out")
    return answers


def compare_chunk(task):
    """Answers how many inputs ran, counts by kind of result, and the differences."""
    part, seed, number, size, tests = task
    from tools import compare_inputs, compare_original
    cases = compare_inputs.cases(part, seed, number, size, tests)
    answers = run_program([case.line() for case in cases])
    kinds = collections.Counter()
    differences = []
    for case, answer in zip(cases, answers):
        expected, known = compare_original.answer(case)
        kinds[" ".join(answer.split(" ")[:2]) if answer.startswith("error") else answer.split(" ")[0]] += 1
        if known:
            kinds["known difference: " + known] += 1
        if answer != expected:
            differences.append((case.describe(), expected, answer))
    return part, len(cases), kinds, differences


def main():
    options = parse_arguments()
    sys.path[:0] = [HERE, os.path.join(options.original, "src")]
    tests = os.path.join(options.original, "tests")
    # The original looks up zone names in the local time zone. This one has no name it could match.
    os.environ["TZ"] = "<-00>0"
    time.tzset()

    os.makedirs(os.path.dirname(PROGRAM), exist_ok=True)
    built = subprocess.run(["blood", "build", "dateutil_compare.main", "-o", PROGRAM], cwd=HERE,
                           capture_output=True, encoding="utf-8")
    if built.returncode != 0:
        raise SystemExit(built.stdout + built.stderr)

    from tools import compare_inputs
    tasks = []
    for part, total in compare_inputs.TOTALS.items():
        if options.only in (None, part):
            tasks.append((part, options.seed, 0, 0, tests))  # the examples of the tests
            chunks = max(1, round(total * options.count / CHUNK))
            tasks += [(part, options.seed, n, CHUNK, tests) for n in range(1, chunks + 1)]

    started = time.time()
    counts, kinds, differences = collections.Counter(), collections.defaultdict(collections.Counter), collections.defaultdict(list)
    with multiprocessing.Pool(options.jobs) as pool:
        for part, count, chunk_kinds, chunk_differences in pool.imap_unordered(compare_chunk, tasks):
            counts[part] += count
            kinds[part] += chunk_kinds
            differences[part] += chunk_differences
    for part, count in counts.items():
        print(f"{part}: {count} inputs, {len(differences[part])} differences")
        for kind, n in sorted(kinds[part].items()):
            print(f"    {n:8} {kind}")
        for described, expected, answer in sorted(differences[part], key=lambda d: len(d[0]))[:options.show]:
            print(f"  {described}\n    original: {expected}\n    blood:    {answer}")
    print(f"seed {options.seed}, {time.time() - started:.0f} s")
    return 1 if any(differences.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
