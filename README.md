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