#!/usr/bin/env python3

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

# argument parsing
parser = argparse.ArgumentParser()
parser.add_argument("-b", "--syclbench-dir", type=Path, help="override syclbenchmarks path", default=Path("../SYCLBenchmarks"))
parser.add_argument("-s21", "--sylkan21-dir", type=Path, help="override sylkan21 path", default=Path("../sylkan21"))
parser.add_argument("-s26", "--sylkan26-dir", type=Path, help="override sylkan26 path", default=Path("../sylkan26"))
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

sylkan21_clang = sylkan21_bin_dir / "clang"
sylkan26_clang = sylkan26_bin_dir / "clang"

sycl_param = "-fsycl -fsycl-targets=spir64-vulkan-unknown-sycldevice"

os.chdir(sylkan21_bin_dir)
stl_overrides = " ".join([f"-include {sylkan21_dir / 'stl-overrides' / override}" for override in ("yvals_core.h", "tuple")])
build_command = f"{sylkan21_clang} -O2 {sycl_param} {stl_overrides} -isystem{sylkan21_build_dir / 'include'} {sycl_mmul_dir / 'main.cpp'} -L{sylkan21_build_dir / 'lib'} -o {exe_dir / 'mmul_21.exe'}"
print(build_command)
subprocess.run(build_command, shell=True, cwd=sylkan21_bin_dir)

build_command = f"{sylkan26_clang} -O2 {sycl_param} -isystem{sylkan26_build_dir / 'include'} {sycl_mmul_dir / 'main.cpp'} -L{sylkan26_build_dir / 'lib'} -o {exe_dir / 'mmul_26.exe'}"
print(build_command)
subprocess.run(build_command, shell=True, cwd=sylkan26_bin_dir)

build_command = f"{sylkan26_clang} -O2 {sycl_param} -isystem{sylkan26_build_dir / 'include'} {sycl_mmul_loc_dir / 'main.cpp'} -L{sylkan26_build_dir / 'lib'} -o {exe_dir / 'mmul_loc_26.exe'}"
print(build_command)
subprocess.run(build_command, shell=True, cwd=sylkan26_bin_dir)

# Use the SYCLBenchmarks directory to store artifacts, because we will need to have a non conflicting way to store shaders anyway
for (mmul_dir, vulkan_env) in [(vulkan_mmul_dir, "vulkan1.1"), (vulkan_mmul_loc_dir, "vulkan1.2")]:
    subprocess.run(f"cmake -B {mmul_dir / 'build'} -S {mmul_dir} -DCMAKE_BUILD_TYPE=Release", shell=True)
    subprocess.run(f"cmake --build {mmul_dir / 'build'} --config Release", shell=True)

    shader = mmul_dir / 'shaders' / 'MMul.comp'
    subprocess.run(f"glslangValidator --target-env {vulkan_env} {shader} -o {shader}.spv", shell=True)
    subprocess.run(f"spirv-opt -O {shader}.spv -o {shader}.spv", shell=True)

shutil.copyfile(vulkan_mmul_dir / "build" / "Release" / "MMul.exe", exe_dir / "mmul_vk.exe")
shutil.copyfile(vulkan_mmul_loc_dir / "build" / "Release" / "MMul.exe", exe_dir / "mmul_loc_vk.exe")

print(Path(__file__).parent)
