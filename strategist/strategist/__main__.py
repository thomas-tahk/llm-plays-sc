"""CLI entry point for the strategist service."""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys

from .client import run_client


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="strategist",
        description="LLM strategist service (iteration zero: scripted KeepCurrentPlan).",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=11111)
    parser.add_argument(
        "--one-shot",
        action="store_true",
        help="Exit after one Observation/DecisionBundle exchange.",
    )
    parser.add_argument("--log-level", default="INFO")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=args.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

    try:
        return asyncio.run(
            run_client(args.host, args.port, one_shot=args.one_shot)
        )
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
