"""CLI entry-point for the Club Fee Management System."""
from __future__ import annotations
import sys

def main() -> None:
    """Parse CLI arguments and orchestrate the program."""
    if len(sys.argv) != 4:
        print("Usage: bash run.sh <members.csv> <bank.csv> <output_dir>", file=sys.stderr)
        sys.exit(1)
    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]
    raise NotImplementedError


if __name__ == "__main__":
    main()
