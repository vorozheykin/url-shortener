import cProfile
from math import prod
from random import Random
from time import perf_counter

from url_shortener.generator import generate_code

SAMPLE_SIZE = 100_000
CODE_SPACE = (36**6 - 1) // 7
DRAWS = 20_764
TRIALS = 100


def benchmark() -> None:
    """Generate a fixed number of short codes."""
    for _ in range(SAMPLE_SIZE):
        generate_code()


def has_collision(rng: Random) -> bool:
    """Check whether a collision occurs within one simulation."""
    seen: set[str] = set()

    for _ in range(DRAWS):
        code = generate_code(choose=rng.choice)

        if code in seen:
            return True

        seen.add(code)

    return False


def main() -> None:
    """Profile code generation and estimate collision probability."""
    start = perf_counter()
    benchmark()
    elapsed = perf_counter() - start

    print(f"{SAMPLE_SIZE:,} codes in {elapsed:.3f} s")
    print(f"{SAMPLE_SIZE / elapsed:,.0f} codes/s")

    profiler = cProfile.Profile()
    profiler.runcall(benchmark)
    profiler.print_stats(sort="cumulative")

    probability = 1 - prod(1 - i / CODE_SPACE for i in range(DRAWS))

    rng = Random(42)
    hits = sum(has_collision(rng) for _ in range(TRIALS))

    print(f"Theory: {probability:.2%}")
    print(f"Simulation: {hits}/{TRIALS} ({hits / TRIALS:.2%})")


if __name__ == "__main__":
    main()
