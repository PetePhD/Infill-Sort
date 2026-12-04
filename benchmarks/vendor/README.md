# Benchmark dependencies

The standalone Infill Sort implementations use their language's standard library. The benchmark includes two third-party comparators for reproducibility.

| Implementation | Pinned source | License |
|---|---|---|
| C++ TimSort, version 2.1.0 | [Upstream project](https://github.com/timsort/cpp-TimSort) · [Vendored header](timsort/timsort.hpp) | [MIT and copyright notices](timsort/LICENSE) |
| Igor van den Hoven's quadsort | [Upstream revision 4c35722](https://github.com/scandum/quadsort/tree/4c357224cd9b53382248affc64e295726697bd35) · [Vendored source](quadsort/quadsort.c) | [Unlicense](quadsort/LICENSE) |

The C bridge instantiates quadsort for the benchmark's eight-byte records and compares the signed key. The original upstream notices are included with the vendored files. [C bridge](../quad_bridge.c)
