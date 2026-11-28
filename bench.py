#!/usr/bin/env python3

import ctypes
import sys
import os
import shutil
import subprocess
import datetime
import statistics
import signal
import argparse
import math
import re
from pathlib import Path

# Disable the Windows error reporting dialog to not stall benchmark run
if os.name == "nt":
    ctypes.windll.kernel32.SetErrorMode(3)

# argument parsing
parser = argparse.ArgumentParser()
parser.add_argument("-b", "--syclbench-dir", type=Path, help="override syclbenchmarks path", default=Path("../SYCLBenchmarks"))
parser.add_argument("-s21", "--sylkan21-dir", type=Path, help="override sylkan21 path", default=Path("../sylkan21"))
parser.add_argument("-s26", "--sylkan26-dir", type=Path, help="override sylkan26 path", default=Path("../sylkan26"))
parser.add_argument("-r", "--repetitions", type=int, help="the minimum amount of times to run each program", default=5)
parser.add_argument("-v", "--verbose", help="increase output verbosity", action="store_true")
args = parser.parse_args()

syclbench_dir = args.syclbench_dir.resolve()
sylkan21_dir = args.sylkan21_dir.resolve()
sylkan26_dir = args.sylkan26_dir.resolve()

exe_dir = Path(__file__).parent / "build"
sylkan21_build_dir = sylkan21_dir / "build"
sylkan21_bin_dir = sylkan21_build_dir / "bin"
sylkan26_build_dir = sylkan26_dir / "build"
sylkan26_bin_dir = sylkan26_build_dir / "bin"

exe_dir.mkdir(exist_ok=True)
if not sylkan21_bin_dir.exists():
    sys.exit(f"Could not find sylkan21 build dir at {sylkan21_bin_dir}. Did you compile it with the ninja generator under the build directory?")
if not sylkan26_bin_dir.exists():
    sys.exit(f"Could not find sylkan26 build dir at {sylkan26_bin_dir}. Did you compile it with the ninja generator under the build directory?")
if not syclbench_dir.exists():
    sys.exit(f"Could not find SYCLBenchmarks dir at {syclbench-dir}.")

sycl_mmul_dir = syclbench_dir / "src" / "SYCL" / "MMul"
sycl_mmul_loc_dir = syclbench_dir / "src" / "SYCL" / "MMulLocal"
vulkan_mmul_dir = syclbench_dir / "src" / "Vulkan" / "MMul"
vulkan_mmul_loc_dir = syclbench_dir / "src" / "Vulkan" / "MMulLocal"

def vprint(*sargs, **kwargs):
    if args.verbose:
        print(*sargs, **kwargs)

# (label, cwd)
programs = [("mmul_21", sylkan21_bin_dir), ("mmul_26", sylkan26_bin_dir), ("mmul_loc_26", sylkan26_bin_dir), ("mmul_vk", vulkan_mmul_dir), ("mmul_loc_vk", vulkan_mmul_loc_dir)]

#programs_to_run = [{ "label": f"{prog}_{arguments}", "args": arguments, "path": os.path.join(".", prog), "csv_params": [], "cwd": cwd } for prog, arguments in programs]
programs_to_run = []

for (prog, cwd) in programs:
    for size in [2048, 4096, 8192]:
        for block in [8, 16, 32]:
            programs_to_run += [{"label": prog, "args": f"{size} {block}", "path": exe_dir / prog, "csv_params": [size, block], "cwd": cwd}]

vprint(programs_to_run)

def unique_label(prog):
    return prog["label"] if (not "csv_params" in prog) else f"{prog['label']}_{','.join([str(x) for x in prog['csv_params']])}"

# benchmark running
labels = ["host time (ms)", "kernel time (ms)"]
param_labels = ["size", "wg size"]

measurements = {}
for program in programs_to_run:
    measurements[unique_label(program)] = [[] for _ in range(len(labels))]

date = datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S')
f = open(f"raw-bench-{date}.csv", "w")
f.write(f"program,{','.join(param_labels)}{',' if len(param_labels) > 0 else ''}{','.join(labels)}\n")

for _ in range(args.repetitions):
    for program in programs_to_run:
        measurement_name = program["label"]
        print(measurement_name, program['csv_params'])
        env = os.environ
        if "21" in program["path"].stem:
            env["SYCL_DEVICE_FILTER"] = "vulkan:gpu:0"
        elif "26" in program["path"].stem:
            env["ONEAPI_DEVICE_SELECTOR"] = "vulkan:0"
        proc = subprocess.run(f"{program['path']} {program['args']}", cwd=program["cwd"], env=env, capture_output=True, shell=True)
        times = proc.stdout
        stderr = proc.stderr.decode("ascii").strip()
        if stderr:
            vprint(stderr)
        vprint(times)
        aggregate_times = re.findall(r"(\d+) ms", times.decode("ascii").strip(), re.M)
        wrong = "correct" not in times.decode("ascii").strip()
        measurement = [float(-1.0) for _ in labels]
        if len(aggregate_times) == 2 and not wrong:
            measurement = [float(meas) for meas in aggregate_times]
        vprint(measurement)
        for k, val in enumerate(measurement):
            measurements[unique_label(program)][k].append(val)
        f.write(f"{measurement_name},{','.join([str(x) for x in program['csv_params']])}{',' if len(param_labels) > 0 else ''}{','.join([str(x) for x in measurement])}\n")

f.close()
vprint()


for program in programs_to_run:
    print(f"{program['label']} {' '.join([str(x) for x in program['csv_params']])}")
    for i, label in enumerate(labels):
        mean = statistics.fmean(measurements[unique_label(program)][i])
        stdev = 0 if len(measurements[unique_label(program)][i]) < 2 else statistics.stdev(measurements[unique_label(program)][i], mean)
        print(f"{label:<32}: {mean:<12.2f} stdev: {stdev:<14.5f}")
    print()