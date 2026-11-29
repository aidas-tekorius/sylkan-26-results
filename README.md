# Sylkan26 Results

This repository contains the results and scripts for evaluating [Sylkan26](https://github.com/aidas-tekorius/intel-llvm/tree/sylkan26).

3 different machines were used to run the benchmarks as described in the table below.

| Identifier | CPU                  | GPU                        | GPU driver version | Windows version | Windows build number | Vulkan SDK version |
|------------|----------------------|----------------------------|--------------------|-----------------|----------------------|--------------------|
| rtx3060    | Intel Core i5-9600K  | NVIDIA GeForce RTX 3060    | 595.97             | 10              | 19044                | 1.4.328.1          |
| rtx5060    | Intel Core i9-14900K | NVIDIA GeForce RTX 5060 Ti | 581.29             | 11              | 26100                | 1.4.363.1          |
| rx9060     | AMD Ryzen 7 9800X3D  | AMD Radeon RX 9060 XT      | 25.9.1             | 11              | 26100                | 1.4.363.1          |

## Compilation script

`compile.py` is a script that expects source trees of [Sylkan21](https://github.com/aidas-tekorius/sylkan-21),
[Sylkan26](https://github.com/aidas-tekorius/intel-llvm/tree/sylkan26), and
[SYCLBenchmarks](https://github.com/aidas-tekorius/SYCLBenchmarks), which can be specified with their respective parameters.
Sylkan21 and Sylkan26 should be built with the [Ninja](https://ninja-build.org/) single config generator as well as with Vulkan support
(if using the `buildbot` configure scripts, specify `--vulkan`). Compilation requires a recent [Vulkan SDK](https://vulkan.lunarg.com/)
installed.

The script compiles the `MMul[Local]` examples for both SYCL and Vulkan. The SYCL compilation simply invokes the `clang++`
driver with the appropriate arguments. The Vulkan compilation uses CMake and implicitly expects a Visual Studio multi config generator.
The build artifacts for Vulkan get stored in a `build` directory in the source directory. The shaders for the Vulkan compilation get
compiled with `glslangValidator` and optimized with `spirv-opt` from the Vulkan SDK.

```
usage: compile.py [-h] [-b SYCLBENCH_DIR] [-s21 SYLKAN21_DIR] [-s26 SYLKAN26_DIR]

options:
  -h, --help            show this help message and exit
  -b SYCLBENCH_DIR, --syclbench-dir SYCLBENCH_DIR
                        override syclbenchmarks path
  -s21 SYLKAN21_DIR, --sylkan21-dir SYLKAN21_DIR
                        override sylkan21 path
  -s26 SYLKAN26_DIR, --sylkan26-dir SYLKAN26_DIR
                        override sylkan26 path
```

Generates the following executables in `./build/`:

| Executable      | Environment | Build tool         | Uses local memory |
|-----------------|-------------|--------------------|-------------------|
| mmul_21.exe     | SYCL        | Sylkan21 `clang++` | No                |
| mmul_26.exe     | SYCL        | Sylkan26 `clang++` | No                |
| mmul_loc_26.exe | SYCL        | Sylkan26 `clang++` | Yes               |
| mmul_vk.exe     | Vulkan      | CMake              | No                |
| mmul_loc_vk.exe | Vulkan      | CMake              | Yes               |

## Benchmark runner script

`bench.py` is a script that runs the built binaries in the `build` directory and saves their output in a csv file. The number of
repetitions can be specified as a parameter, with the default being 5.

```
usage: bench.py [-h] [-b SYCLBENCH_DIR] [-s21 SYLKAN21_DIR] [-s26 SYLKAN26_DIR] [-r REPETITIONS] [-v]

options:
  -h, --help            show this help message and exit
  -b SYCLBENCH_DIR, --syclbench-dir SYCLBENCH_DIR
                        override syclbenchmarks path
  -s21 SYLKAN21_DIR, --sylkan21-dir SYLKAN21_DIR
                        override sylkan21 path
  -s26 SYLKAN26_DIR, --sylkan26-dir SYLKAN26_DIR
                        override sylkan26 path
  -r REPETITIONS, --repetitions REPETITIONS
                        the minimum amount of times to run each program
  -v, --verbose         increase output verbosity
```

## Visualization notebook

`visualize.ipynb` is a Jupyter notebook that generates the plots in `plots/`.

## Acknowledgments

https://github.com/tadeaustria for writing Sylkan21 and SYCLBenchmarks.