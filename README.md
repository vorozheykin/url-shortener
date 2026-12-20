# URL Shortener
A final project for the MIPT course *Fundamentals of Python Programming*.

The goal of this project is to develop a Python application that creates
short URLs, redirects visitors to the original URLs, and collects visit statistics.

The project explores the application of combinatorics on words
and elementary coding theory to short URL generation.

## Planned Features
- Short URL generation using Lyndon words
- Custom aliases
- Single-character substitution detection
- Link expiration and manual deactivation
- Visit statistics by date
- Command-line interface (CLI)
- REST API with interactive documentation
- Persistent storage using SQLite

## Mathematical Background
The proposed generation algorithm is based on three principles:

- **Lyndon words** — choosing the lexicographically smallest
  representative of each primitive necklace.
- **Cyclic equivalence** — all cyclic rotations of a generated code
  correspond to the same destination URL.
- **Modular arithmetic** — a checksum allows the detection
  of any single-character substitution.

The algorithm uses an alphabet of 36 characters and generates
codes of length 7, providing 310,968,905 distinct canonical codes.

## Project Status
Under development.

## Performance Profiling

The code generation algorithm was profiled using Python's built-in
`cProfile` module. Execution time was measured separately using
`time.perf_counter()` to exclude profiling overhead.

### Reproduction

```bash
uv run python -m benchmarks.profile_generator
```

### Environment

- Apple MacBook Air M1
- macOS
- Python 3.13.9

### Results

| Metric | Value |
|---|---:|
| Generated codes | 100,000 |
| Execution time | 1.141 s |
| Throughput | 87,637 codes/s |
| Average generation time | 11.41 µs |
| Profiled execution time | 2.506 s |
| Function calls | 8,999,652 |

### Cumulative execution time

| Operation | Time | Share |
|---|---:|---:|
| Random character selection | 1.822 s | 72.71% |
| Canonical rotation | 0.229 s | 9.14% |
| Check digit calculation | 0.175 s | 6.98% |

### Conclusion

Random character selection accounts for most of the execution time.

Although the current canonical rotation algorithm has O(n²) time
complexity, it accounts for approximately 9% of the profiled execution
time for seven-character codes.

The current implementation provides sufficient performance for the
project's intended workload. No optimization was considered necessary
at this stage.

## Collision Probability Experiment

The generator produces uniformly distributed canonical codes from
a space of 310,968,905 possible values.

According to the birthday problem, the probability of at least one
collision among k independently generated codes is:

$$
P(\text{collision}) =
1 - \prod_{i=0}^{k-1}\left(1-\frac{i}{N}\right)
$$

where N is the number of possible canonical codes.

A Monte Carlo simulation was performed using the same generation
algorithm with a seeded pseudorandom number generator.

### Experimental parameters

| Parameter | Value |
|---|---:|
| Code space | 310,968,905 |
| Maximum draws per trial | 20,764 |
| Number of trials | 100 |
| Random seed | 42 |

### Results

| Metric | Value |
|---|---:|
| Theoretical probability | 50.00% |
| Observed collision frequency | 59.00% |
| Standard deviation of the number of successful trials | ≈ 5 |

The observed result is approximately 1.8 standard deviations above
the expected value, which is plausible given the sample size.

The application handles collisions by enforcing code uniqueness
in SQLite and retrying automatic code generation when necessary.

## Debugging and Regression Testing

### Potential infinite loop in code generation

#### Problem

The original implementation used an unbounded `while True` loop
to reject the non-primitive code `0000000`.

An injected character source that continuously returned zero
could prevent the generator from terminating.

#### Reproduction

A deterministic regression test supplied ten consecutive invalid
words followed by a valid word.

The original implementation continued to the eleventh attempt
instead of raising an exception.

#### Solution

The unbounded loop was replaced with a bounded loop using
`MAX_GENERATION_ATTEMPTS = 10`.

If all attempts fail, the generator raises a `RuntimeError`.

#### Regression test

```bash
uv run python -m pytest tests/test_generator.py -k stops_after_ten_attempts
```

The test verifies that the generator stops after ten unsuccessful
attempts without consuming additional characters.

| Implementation | Result |
|---|---|
| Original implementation | FAILED |
| Corrected implementation | PASSED |