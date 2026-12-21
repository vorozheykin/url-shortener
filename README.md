# Lyndon — URL Shortener

A final project for the *Fundamentals of Python Programming* course
at the Moscow Institute of Physics and Technology (MIPT).

Lyndon is a URL shortening application that demonstrates how
combinatorics on words, elementary coding theory and probability
theory can be applied to practical software development.

The project is named after **Lyndon words**, a fundamental concept
in combinatorics on words.

Its central idea is to represent short URLs using canonical
representatives of cyclic equivalence classes while maintaining
a mathematical invariant that enables error detection.

## Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Command-Line Interface](#command-line-interface)
- [REST API](#rest-api)
- [Link Management Rules](#link-management-rules)
- [Configuration](#configuration)
- [Mathematical Background](#mathematical-background)
- [Project Architecture](#project-architecture)
- [Computational Complexity](#computational-complexity)
- [Testing](#testing)
- [Code Quality](#code-quality)
- [Continuous Integration](#continuous-integration)
- [Performance Profiling](#performance-profiling)
- [Collision Probability Experiment](#collision-probability-experiment)
- [Debugging and Regression Testing](#debugging-and-regression-testing)
- [Course Topics Applied](#course-topics-applied)
- [Limitations](#limitations)
- [References and Acknowledgements](#references-and-acknowledgements)
- [Author](#author)

## Features

- Short URL generation using Lyndon words
- Cyclic equivalence of generated codes
- Single-character substitution detection for generated codes
- More than 310 million distinct canonical codes
- Custom aliases
- Link expiration and manual deactivation
- Visit statistics grouped by date
- Command-line interface (CLI)
- REST API with interactive documentation
- Persistent SQLite storage
- Demonstration data
- Automated testing and continuous integration

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Programming language |
| uv | Dependency and environment management |
| SQLite | Persistent storage |
| FastAPI | HTTP API |
| Uvicorn | ASGI server |
| pytest | Automated testing |
| Ruff | Linting and formatting |
| mypy | Static type checking |
| GitHub Actions | Continuous integration |

## Installation

### Requirements

- Python 3.13 or later
- [uv](https://docs.astral.sh/uv/)
- Git

### Clone the repository

```bash
git clone https://github.com/vorozheykin/url-shortener.git
cd url-shortener
```

### Install dependencies

```bash
uv sync --locked
```

### Initialize the database

```bash
uv run lyndon init
```

The application uses `lyndon.db` in the current working directory
by default.

## Quick Start

Load demonstration data into an empty database.

```bash
uv run lyndon demo
uv run lyndon list
```

The demo creates 15 reproducible Lyndon codes and 15 custom aliases.
Synthetic visits span seven UTC dates ending today. Dates without visits
are omitted. The table shows a sample of the 30 destinations.

| Code | Destination | Status | Visits |
|---|---|---|---:|
| `abracas` | MIPT | Active | 142 |
| `ozon` | Ozon | Active | 128 |
| `kvant` | Kvantik | Active | 33 |
| `chess` | Chess Federation of Russia | Active | 0 |
| `temporary` | Kassir.ru | Expires in 24 hours | 5 |
| `expired-link` | Detsky Mir | Expired | 12 |
| `disabled` | Fontanka | Disabled | 8 |

Run `uv run lyndon stats kvant` to see the first seven positive Fibonacci
numbers as daily visit counts. Expired and disabled links retain their history.
To try the demo separately, run `uv run lyndon --db sample.db demo` and
use the same `--db sample.db` option for subsequent CLI commands.
The default HTTP server reads `lyndon.db`.

Start the HTTP server from the same directory.

```bash
uv run uvicorn url_shortener.api:create_app --factory
```

Open the following URLs in a browser.

| URL | Purpose |
|---|---|
| http://127.0.0.1:8000/docs | Interactive API documentation |
| http://127.0.0.1:8000/s/abracas | Redirect to the MIPT website |
| http://127.0.0.1:8000/s/bracasa | Redirect using a cyclic rotation |
| http://127.0.0.1:8000/links/abracas/stats | Visit statistics |

Both redirect URLs correspond to the same stored link.

To demonstrate error detection, replace the last character
of `abracas` with `t`.

```text
http://127.0.0.1:8000/s/abracat
```

The application rejects the modified code because it violates
the checksum invariant.

## Command-Line Interface

Display available commands.

```bash
uv run lyndon --help
```

### Create a link

```bash
uv run lyndon create https://www.wikipedia.org
```

### Create a custom alias with a 24-hour lifetime

```bash
uv run lyndon create https://www.wikipedia.org -a wiki -t 24
```

### Manage links

```bash
uv run lyndon list
uv run lyndon show wiki
uv run lyndon stats wiki
uv run lyndon disable wiki
```

### Use a separate database

```bash
uv run lyndon --db example.db init
uv run lyndon --db example.db demo
```

Invalid arguments and application errors produce a non-zero exit code.

## REST API

Start the development server.

```bash
uv run uvicorn url_shortener.api:create_app --factory --reload
```

Interactive documentation is available at
[Swagger UI](http://127.0.0.1:8000/docs).

### Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/links` | Create a short link |
| GET | `/links` | List stored links |
| GET | `/links/{code}` | Retrieve link details |
| GET | `/links/{code}/stats` | Retrieve visit statistics |
| PATCH | `/links/{code}/disable` | Disable a link |
| GET | `/s/{code}` | Redirect to the original URL |

### Create a link

```bash
curl -X POST http://127.0.0.1:8000/links \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.wikipedia.org", "alias": "wikipedia"}'
```

### Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `url` | String | Yes | Original destination URL |
| `alias` | String | No | Custom short code |
| `expires_at` | Datetime | No | Expiration timestamp in UTC |

### Follow a short link

```bash
curl -i http://127.0.0.1:8000/s/wikipedia
```

A successful request returns an HTTP 302 redirect.

### Retrieve statistics

```bash
curl http://127.0.0.1:8000/links/wikipedia/stats
```

### HTTP Error Handling

| Status | Meaning |
|---|---|
| 400 | Invalid application input |
| 404 | Link not found |
| 409 | Alias already taken |
| 410 | Link expired or disabled |
| 422 | Request validation failed |

## Link Management Rules

- Custom aliases must contain 3–32 lowercase ASCII letters,
  digits, hyphens or underscores.
- Seven-character alphanumeric aliases are reserved for generated codes.
- Links without an expiration time remain valid until disabled.
- A link expires when the current time reaches its expiration time.
- All timestamps are stored and processed in UTC.
- A visit is recorded when a link is successfully resolved.
- Failed redirects do not count as visits.
- Visit statistics are grouped by UTC calendar date.
- Cyclic rotations of a generated code share the same visit statistics.

## Configuration

The application supports environment-based configuration.

| Variable | Default | Description |
|---|---|---|
| `LYNDON_LOG_LEVEL` | `WARNING` | Application logging level |

Example for macOS and Linux:

```bash
export LYNDON_LOG_LEVEL=INFO
```

Supported levels include `DEBUG`, `INFO`, `WARNING`, `ERROR`
and `CRITICAL`.

An example configuration is provided in `.env.example`.

Environment variables must be set before starting the application.

## Mathematical Background

The mathematical foundation of the project comes from
**combinatorics on words**, a branch of discrete mathematics
that studies finite and infinite sequences of symbols and
their combinatorial properties.

The application combines several mathematical concepts.

- Words over finite alphabets
- Primitive words
- Cyclic equivalence
- Necklaces
- Lyndon words
- Modular arithmetic
- Error-detecting codes
- The birthday problem
- Monte Carlo simulation

### 1. Alphabets and Words

Let $\Sigma$ be a finite, totally ordered alphabet consisting
of $q$ distinct symbols.

```math
\Sigma = \{a_0,a_1,\ldots,a_{q-1}\}
```

A word of length $n$ over $\Sigma$ is a finite sequence

```math
w = w_1w_2\cdots w_n,
\qquad w_i \in \Sigma.
```

The length of a word is denoted by $|w|$.

The set of all words of length $n$ is denoted by $\Sigma^n$,
and its cardinality is

```math
|\Sigma^n| = q^n.
```

The application uses an alphabet of 36 symbols.

```text
0123456789abcdefghijklmnopqrstuvwxyz
```

Therefore,

```math
q = |\Sigma| = 36.
```

For words of length seven, the total number of unrestricted
words is

```math
36^7 = 78\,364\,164\,096.
```

### 2. Primitive Words

Given a non-empty word $u$, its $k$-th power is obtained
by concatenating $k$ copies of $u$.

```math
u^k = \underbrace{uu\cdots u}_{k\text{ copies}}
```

For example,

```math
(\mathtt{ab})^3 = \mathtt{ababab}.
```

A non-empty word $w$ is called **primitive** if it cannot
be expressed as a non-trivial power of a shorter word.

Formally,

```math
w \text{ is primitive}
\iff
\nexists u\in\Sigma^+,\ k\geq 2
\text{ such that } w=u^k.
```

| Word | Primitive | Explanation |
|---|---|---|
| `abc` | Yes | No shorter repeating block |
| `abab` | No | $(ab)^2$ |
| `abcabc` | No | $(abc)^2$ |
| `aaaaaaa` | No | $a^7$ |
| `abracas` | Yes | No shorter repeating block |

Primitive words are important because all their cyclic
rotations are distinct.

### 3. Cyclic Rotations

A cyclic rotation moves a prefix of a word to its end.

For a word

```math
w = w_1w_2\cdots w_n,
```

define the left cyclic rotation by $k$ positions as

```math
\rho_k(w)
=
w_{k+1}\cdots w_nw_1\cdots w_k,
\qquad 0\leq k < n.
```

For example,

```math
\rho_2(\mathtt{abcde})=\mathtt{cdeab}.
```

The set of all cyclic rotations of a word is

```math
R(w)=\{\rho_k(w)\mid 0\leq k < n\}.
```

Consider the word `abracas`.

| $k$ | $\rho_k(w)$ |
|---:|---|
| 0 | `abracas` |
| 1 | `bracasa` |
| 2 | `racasab` |
| 3 | `acasabr` |
| 4 | `casabra` |
| 5 | `asabrac` |
| 6 | `sabraca` |

All seven rotations are distinct.

In contrast, the word `abab` has only two distinct rotations.

```math
R(\mathtt{abab})
=
\{\mathtt{abab},\mathtt{baba}\}.
```

A word of length $n$ is primitive if and only if it has
exactly $n$ distinct cyclic rotations.

```math
w \text{ is primitive}
\iff
|R(w)|=|w|.
```

### 4. Cyclic Equivalence and Necklaces

Two words $u,v\in\Sigma^n$ are cyclically equivalent if
one can be obtained from the other by a cyclic rotation.

```math
u\sim v
\iff
\exists k\in\{0,\ldots,n-1\}
\text{ such that } v=\rho_k(u).
```

This relation is an equivalence relation.

- **Reflexivity** follows from $\rho_0(w)=w$.
- **Symmetry** follows from the existence of inverse rotations.
- **Transitivity** follows from the composition of rotations.

The equivalence class of a word is called a **necklace**.

```math
[w]=\{v\in\Sigma^n\mid v\sim w\}=R(w).
```

Intuitively, imagine writing the symbols of a word around
a circular necklace.

Choosing a different starting position produces a different
linear representation of the same circular arrangement.

The application treats every cyclic rotation within a valid
generated necklace as a representation of the same short link.

For example,

```text
/s/abracas
/s/bracasa
/s/casabra
/s/sabraca
```

All four URLs resolve to the same destination.

Only one representative of the equivalence class needs
to be stored in the database.

### 5. Lyndon Words

A **Lyndon word** is a non-empty word that is strictly
lexicographically smaller than each of its non-trivial
cyclic rotations.

Formally, a word $w\in\Sigma^n$ is a Lyndon word if

```math
w <_{\mathrm{lex}} \rho_k(w)
\qquad
\forall k\in\{1,\ldots,n-1\}.
```

Equivalently, a Lyndon word is the lexicographically smallest
representative of a primitive necklace.

Every primitive necklace contains exactly one Lyndon word.

Consider the following primitive necklace.

```math
R(\mathtt{abc})
=
\{\mathtt{abc},\mathtt{bca},\mathtt{cab}\}.
```

Since

```math
\mathtt{abc}<_{\mathrm{lex}}\mathtt{bca}
<_{\mathrm{lex}}\mathtt{cab},
```

the word `abc` is its Lyndon representative.

The same principle applies to the seven-character codes
generated by the application.

| Word | Primitive | Lyndon word |
|---|---|---|
| `abc` | Yes | Yes |
| `bca` | Yes | No |
| `aab` | Yes | Yes |
| `aba` | Yes | No |
| `abab` | No | No |
| `abracas` | Yes | Yes |
| `casabra` | Yes | No |

The strict inequality is essential.

For example, `abab` is lexicographically minimal among
its rotations, but

```math
\rho_2(\mathtt{abab})=\mathtt{abab}.
```

Therefore, `abab` is not a Lyndon word.

### 6. Canonical Representation

The application defines a canonicalization function

```math
C(w)=\min_{\mathrm{lex}} R(w).
```

For every cyclic rotation of $w$, the canonical representation
remains unchanged.

```math
C(\rho_k(w))=C(w).
```

Canonicalization is also idempotent.

```math
C(C(w))=C(w).
```

These properties allow the application to normalize
different representations of the same generated code
before performing a database lookup.

```python
canonical_rotation("abracas")  # 'abracas'
canonical_rotation("bracasa")  # 'abracas'
canonical_rotation("casabra")  # 'abracas'
canonical_rotation("sabraca")  # 'abracas'
```

For primitive input words, the result of canonicalization
is a Lyndon word.

### 7. Counting Lyndon Words

A classical result in combinatorics on words gives the
number of Lyndon words of length $n$ over an alphabet
of size $q$.

```math
L_q(n)
=
\frac{1}{n}
\sum_{d\mid n}\mu(d)q^{n/d},
```

where $\mu$ is the Möbius function.

The Möbius function is defined by

```math
\mu(d)=
\begin{cases}
1, & d=1,\\
0, & p^2\mid d \text{ for some prime } p,\\
(-1)^r, & d \text{ is a product of } r
\text{ distinct primes}.
\end{cases}
```

When $n$ is prime, its only positive divisors are $1$ and $n$.

Consequently,

```math
L_q(n)=\frac{q^n-q}{n}.
```

For the alphabet and word length used in this project,

```math
L_{36}(7)
=
\frac{36^7-36}{7}
=
11\,194\,880\,580.
```

This is the number of all Lyndon words of length seven
over the chosen alphabet.

The application uses a smaller subset satisfying an additional
checksum constraint.

### 8. Checksum Construction

Each symbol is assigned its position in the ordered alphabet.

```math
\varphi:\Sigma\rightarrow\mathbb{Z}_{36}
```

For example,

```math
\varphi(\mathtt{0})=0,\qquad
\varphi(\mathtt{a})=10,\qquad
\varphi(\mathtt{z})=35.
```

Let

```math
x_i=\varphi(w_i).
```

The generator independently selects six uniformly distributed
symbols and computes the seventh symbol using modular arithmetic.

```math
x_7=
\left(-\sum_{i=1}^{6}x_i\right)\bmod 36.
```

The resulting word satisfies the following invariant.

```math
\boxed{
\sum_{i=1}^{7}x_i\equiv 0\pmod{36}
}
```

Consider the word `abraca`.

| Symbol | a | b | r | a | c | a |
|---|---:|---:|---:|---:|---:|---:|
| Value | 10 | 11 | 27 | 10 | 12 | 10 |

The sum of the first six symbol values is

```math
10+11+27+10+12+10=80.
```

Therefore,

```math
x_7=(-80)\bmod 36=28.
```

The symbol with index 28 is `s`.

The resulting word is `abracas`.

Its checksum satisfies

```math
80+28=108=3\cdot36.
```

### 9. Compatibility with Cyclic Rotations

The checksum depends only on the sum of symbol values.

A cyclic rotation preserves this sum.

Define

```math
S(w)=\sum_{i=1}^{|w|}\varphi(w_i)\pmod{36}.
```

Then

```math
S(\rho_k(w))=S(w)
```

for every cyclic rotation.

In particular,

```math
S(w)=0
\implies
S(C(w))=0.
```

This property allows checksum validation and canonicalization
to work together.

The application can verify a rotated code directly, even when
the originally calculated check digit has moved to another
position.

### 10. Single-Character Error Detection

Suppose a valid generated word contains a symbol with value
$x_j$ that is replaced by a different symbol with value $y_j$.

The modified checksum becomes

```math
S(w')\equiv S(w)-x_j+y_j\pmod{36}.
```

Since the original checksum is zero,

```math
S(w')\equiv y_j-x_j\pmod{36}.
```

Both values belong to $\lbrace 0,\ldots,35\rbrace$, and $x_j\neq y_j$.

Therefore,

```math
0<|y_j-x_j|<36.
```

It follows that

```math
\boxed{S(w')\not\equiv0\pmod{36}}.
```

Every single-character substitution within the alphabet
is detectable.

| Code | Checksum valid |
|---|---|
| `abracas` | Yes |
| `bracasa` | Yes |
| `abracat` | No |
| `abracbs` | No |

However, the checksum does not guarantee detection of
multiple substitutions or transpositions.

### 11. Why Seven Characters?

The choice of word length is motivated by two mathematical
properties.

```math
7\text{ is prime}
```

and

```math
\gcd(7,36)=1.
```

Since seven is prime, every non-primitive word of length
seven must consist of a single repeated symbol.

Such a word has the form

```math
w=a^7.
```

Let $x=\varphi(a)$.

For this word to satisfy the checksum condition,

```math
7x\equiv0\pmod{36}.
```

Since 7 and 36 are coprime, multiplication by 7 is
invertible modulo 36.

Consequently,

```math
x\equiv0\pmod{36}.
```

The only non-primitive word satisfying the checksum
condition is therefore

```text
0000000
```

Excluding this single word guarantees that every remaining
checksum-valid word is primitive.

As a result, every accepted word has exactly seven distinct
cyclic rotations and a unique Lyndon representative.

### 12. Code Space Cardinality

Let $\mathcal{V}$ denote the set of checksum-valid words
of length seven.

```math
\mathcal{V}
=
\left\{
w\in\Sigma^7
\;\middle|\;
\sum_{i=1}^{7}\varphi(w_i)
\equiv0\pmod{36}
\right\}.
```

The first six symbols can be selected freely.

The seventh symbol is uniquely determined by the checksum.

Therefore,

```math
|\mathcal{V}|=36^6.
```

After excluding the constant zero word,

```math
|\mathcal{V}\setminus\{\mathtt{0000000}\}|
=
36^6-1.
```

Every remaining cyclic equivalence class contains exactly
seven distinct words.

The number of canonical codes is therefore

```math
N=\frac{36^6-1}{7}.
```

Substituting the numerical values gives

```math
N=\frac{2\,176\,782\,336-1}{7}.
```

Finally,

```math
\boxed{N=310\,968\,905}.
```

| Construction stage | Number of words or classes |
|---|---:|
| All seven-character words | 78,364,164,096 |
| All seven-character Lyndon words | 11,194,880,580 |
| All checksum-valid words | 2,176,782,336 |
| Primitive checksum-valid words | 2,176,782,335 |
| Valid canonical codes | 310,968,905 |

### 13. Generalization

The construction can be generalized to an alphabet of size
$q$ and a prime word length $p$ satisfying

```math
\gcd(p,q)=1.
```

Under the additive checksum constraint

```math
\sum_{i=1}^{p}x_i\equiv0\pmod q,
```

the number of valid canonical codes is

```math
\boxed{
N(q,p)=\frac{q^{p-1}-1}{p}
}.
```

The implementation uses the particular case $q=36$ and $p=7$.

### 14. Uniform Distribution

Every initial six-character word is selected with equal
probability under the uniform random model.

The checksum establishes a one-to-one correspondence between
six-character words and checksum-valid seven-character words.

After rejecting the constant zero word, every remaining
word has the same probability of being selected.

Each canonical code has exactly seven distinct preimages
under canonicalization.

Consequently, conditional on successful generation,

```math
\Pr(C(w)=c)
=
\frac{7}{36^6-1}
=
\frac{1}{N}.
```

This uniform distribution allows the classical birthday
problem to be applied to collision probability estimation.

### 15. Generation Algorithm

The generation process combines the mathematical properties
described above.

```mermaid
flowchart TD
    A[Generate six random symbols] --> B[Calculate the check digit]
    B --> C[Construct a seven-character word]
    C --> D{Is the word 0000000?}
    D -->|Yes| E{Attempts remaining?}
    E -->|Yes| A
    E -->|No| F[Raise an exception]
    D -->|No| G[Generate cyclic rotations]
    G --> H[Select the smallest rotation]
    H --> I[Return the Lyndon word]
```

The resulting code satisfies three fundamental properties.

- It is primitive.
- It is the unique Lyndon representative of its necklace.
- Its symbol values sum to zero modulo 36.

## Project Architecture

The application separates user interfaces, business logic,
data storage and mathematical operations.

Both interfaces use the same service layer and SQLite storage.

```mermaid
flowchart TD
    CLI[Command-line interface] --> Service[LinkService]
    API[FastAPI] --> Service
    Demo[Demonstration data] --> Service
    Service --> Generator[Code generator]
    Service --> Storage[SQLiteStorage]
    Storage --> DB[(SQLite)]
```

### Project Structure

| Module | Responsibility |
|---|---|
| `url_shortener/generator.py` | Code generation, validation and cyclic rotations |
| `url_shortener/models.py` | Link and visit data models |
| `url_shortener/database.py` | SQLite operations and persistence |
| `url_shortener/services.py` | Business logic and validation |
| `url_shortener/cli.py` | Command-line interface |
| `url_shortener/api.py` | HTTP endpoints and error handling |
| `url_shortener/demo.py` | Demonstration data initialization |
| `url_shortener/logging_config.py` | Logging configuration |
| `tests/` | Automated tests |
| `benchmarks/` | Performance profiling and collision experiments |
| `.github/workflows/ci.yml` | Continuous integration |

### Design Decisions

- The service layer is shared between the CLI and HTTP API.
- The `LinkStorage` protocol defines the storage interface.
- Dependency injection allows the clock and code generator
  to be replaced during testing.
- SQLite provides persistent storage without requiring a separate
  database server.
- Database constraints enforce code uniqueness.
- Bounded retries prevent infinite loops during code generation.
- Context managers ensure that database connections are closed.
- Application logging is separated from regular CLI output.

## Computational Complexity

Let $n$ denote the code length and $m$ the number of stored links.

The alphabet size is fixed at 36.

| Operation | Time complexity | Auxiliary space |
|---|---|---|
| Checksum calculation | $O(n)$ | $O(1)$ |
| Generate one rotation | $O(n)$ | $O(n)$ |
| Canonical rotation | $O(n^2)$ | $O(n)$ |
| Code validation | $O(n)$ | $O(n)$ |
| Code generation with bounded retries | $O(n^2)$ | $O(n)$ |
| Indexed link lookup | $O(\log m)$ | Database-dependent |

The canonical rotation algorithm generates $n$ rotations.

Constructing each rotation requires $O(n)$ time.

Therefore, the total time complexity is

```math
T(n)=O(n)\cdot O(n)=O(n^2).
```

Rotations are generated lazily using a Python generator.

This avoids storing all rotations simultaneously and keeps
the auxiliary space complexity at $O(n)$.

Since the application uses a fixed code length of seven,
the computational cost of canonicalization is small in practice.

## Testing

The project uses pytest for automated testing.

### Run all tests

```bash
uv run python -m pytest -q
```

### Run individual test modules

```bash
uv run python -m pytest tests/test_generator.py
uv run python -m pytest tests/test_models.py
uv run python -m pytest tests/test_database.py
uv run python -m pytest tests/test_services.py
uv run python -m pytest tests/test_cli.py
uv run python -m pytest tests/test_api.py
```

### Testing Strategy

The test suite covers the following areas.

- Mathematical invariants and cyclic equivalence
- Single-character substitution detection
- Invalid input and exception handling
- Data model validation and immutability
- Database persistence and uniqueness constraints
- Code collision handling
- Expiration boundaries and disabled links
- Visit statistics
- CLI workflows and exit codes
- HTTP endpoints and redirects
- Demonstration data initialization

Tests use temporary databases, controlled clocks and deterministic
character sources where appropriate.

The test suite does not require external network services.

### Mathematical Invariants

The following mathematical properties characterize valid
generated codes and guide the design of the generator tests.

| Property | Invariant |
|---|---|
| Fixed length | $\lvert w\rvert=7$ |
| Checksum | $S(w)=0$ |
| Rotation invariance | $C(\rho_k(w))=C(w)$ |
| Idempotence | $C(C(w))=C(w)$ |
| Primitive generated words | $\lvert R(w)\rvert=7$ |

Single-character substitution tests also verify that replacing
a symbol with any other symbol from the alphabet invalidates
a sample generated code.

## Code Quality

### Linting

```bash
uv run ruff check .
```

### Formatting

```bash
uv run ruff format --check .
```

### Static Type Checking

```bash
uv run mypy url_shortener tests benchmarks
```

The project uses strict mypy configuration.

Development dependencies are defined separately from runtime
dependencies in `pyproject.toml`.

The `uv.lock` file records resolved dependency versions.

## Continuous Integration

GitHub Actions automatically runs checks on every push
and on pull requests targeting the main branch.

1. Install uv and Python.
2. Install locked dependencies.
3. Run Ruff linting.
4. Verify code formatting.
5. Run static type checking with mypy.
6. Execute the pytest suite.

The workflow is defined in `.github/workflows/ci.yml`.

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

Although the current canonical rotation algorithm has $O(n^2)$
time complexity, it accounts for approximately 9% of the profiled
execution time for seven-character codes.

The current implementation provides sufficient performance for the
project's intended workload. No optimization was considered necessary
at this stage.

## Collision Probability Experiment

The generator produces uniformly distributed canonical codes
from a space of

```math
N=310\,968\,905
```

possible values.

### The Birthday Problem

The probability of at least one collision among $k$ independently
generated codes can be derived from the classical birthday problem.

The probability that all generated codes are distinct is

```math
P_{\mathrm{distinct}}(k)
=
\prod_{i=0}^{k-1}
\left(1-\frac{i}{N}\right).
```

Therefore, the probability of at least one collision is

```math
\boxed{
P_{\mathrm{collision}}(k)
=
1-\prod_{i=0}^{k-1}
\left(1-\frac{i}{N}\right)
}.
```

For $k$ small relative to $N$, this probability can be
approximated by

```math
P_{\mathrm{collision}}(k)
\approx
1-e^{-\frac{k(k-1)}{2N}}.
```

The approximate number of draws required to reach a 50%
collision probability is

```math
k_{0.5}\approx\sqrt{2N\ln 2}.
```

For the code space used in this application,

```math
k_{0.5}\approx20\,763.
```

Evaluating the exact probability shows that 20,764 is the
smallest integer number of draws for which the collision
probability exceeds 50%.

### Monte Carlo Simulation

A Monte Carlo simulation was performed using the same generation
algorithm with a seeded pseudorandom number generator.

The simulation records whether at least one repeated canonical
code occurs within each trial.

### Experimental Parameters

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

### Collision Handling

The birthday problem describes collisions among independently
generated candidate codes.

The application enforces code uniqueness at the database level
and retries automatic code generation when a collision occurs.

As a result, a repeated candidate does not overwrite an existing link.

## Debugging and Regression Testing

### Potential Infinite Loop in Code Generation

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

#### Regression Test

```bash
uv run python -m pytest tests/test_generator.py -k stops_after_ten_attempts
```

The test verifies that the generator stops after ten unsuccessful
attempts without consuming additional characters.

| Implementation | Result |
|---|---|
| Original implementation | FAILED |
| Corrected implementation | PASSED |

## Course Topics Applied

| Topic | Application |
|---|---|
| Functions | Validation, code generation and business logic |
| Collections | Lists of links and dictionaries of visit statistics |
| Iterators and generators | Lazy generation of cyclic rotations |
| Object-oriented programming | Service and storage classes |
| Dataclasses | Link and Visit models |
| Mutability and immutability | Mutable links and frozen visit records |
| Composition | Service objects using storage objects |
| Protocols | Storage interface definition |
| Type annotations | Static type checking with mypy |
| Exceptions | Validation and application error handling |
| Context managers | Database connection management |
| Decorators | Dataclasses, API routes and parametrized tests |
| Modules and packages | Separation of application responsibilities |
| Regular expressions | Custom alias validation |
| Date and time | UTC timestamps and link expiration |
| Databases | SQLite persistence and SQL aggregation |
| Testing | Unit and integration tests |
| Logging | Configurable application logging |
| Profiling | Execution time and function call analysis |
| Algorithm analysis | Time and space complexity estimation |
| Randomness | Random code generation and Monte Carlo simulation |

## Limitations

- The application is intended for educational and local use.
- Authentication and user accounts are not implemented.
- The application does not provide a graphical frontend.
- URL validation checks syntax without verifying destination availability.
- The checksum does not guarantee detection of multiple substitutions
  or character transpositions.
- Custom aliases do not support cyclic equivalence or checksums.
- SQLite may become a bottleneck under heavy concurrent write workloads.
- Visit statistics count successful resolutions without distinguishing
  individual users or automated clients.
- The application does not provide protection against malicious
  destination websites.

## References and Acknowledgements

### Mathematical Concepts

- Combinatorics on words
- Primitive words and cyclic equivalence
- Necklaces and Lyndon words
- The Möbius function and enumeration of Lyndon words
- Modular arithmetic
- Elementary error-detecting codes
- The birthday problem
- Monte Carlo simulation

### Software and Documentation

- [Python Documentation](https://docs.python.org/3/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Uvicorn](https://www.uvicorn.org/)
- [uv](https://docs.astral.sh/uv/)
- [pytest](https://docs.pytest.org/)
- [Ruff](https://docs.astral.sh/ruff/)
- [mypy](https://mypy.readthedocs.io/)
- [GitHub Actions](https://docs.github.com/en/actions)

### AI Assistance

ChatGPT was used throughout the development process to support
architecture design, mathematical reasoning, implementation,
debugging, test development and documentation.

## Author

Sergei Vorozheikin

Contemporary Combinatorics

Moscow Institute of Physics and Technology (MIPT)

Fundamentals of Python Programming, 2026