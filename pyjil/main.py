"""Main module for pyjil.

Provides `greet(name)` and a small CLI using argparse.
"""
from typing import Any


def greet(name: str = "world") -> str:
    """Return a greeting for `name`."""
    return f"Hello, {name}!"


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(prog="pyjil", description="Simple pyjil demo CLI")
    parser.add_argument("name", nargs="?", default="world", help="Name to greet")
    args = parser.parse_args()
    print(greet(args.name))


if __name__ == "__main__":
    main()
