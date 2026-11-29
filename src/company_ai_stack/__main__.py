"""Command line: `python -m company_ai_stack demo 5`, `ask`, `evals`."""

from __future__ import annotations

import argparse
import textwrap

from .assistant import build_assistant
from .demos import DEMOS
from .step05_access.identity import SAMPLE_USERS
from .step09_evals.runner import format_report, gate
from .step10_identity.regression import BROKEN_TEMPLATE, run_with_template


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="company-ai-stack",
        description="Build a company AI assistant one layer at a time.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    demo = commands.add_parser("demo", help="show the failure and the fix of one step")
    demo.add_argument("step", type=int, choices=range(1, 11))

    ask = commands.add_parser("ask", help="ask the assistant one question")
    ask.add_argument("question")
    ask.add_argument("--step", type=int, default=8, choices=range(1, 11))
    ask.add_argument("--as", dest="user", default="eve", choices=sorted(SAMPLE_USERS))
    ask.add_argument("--explain", action="store_true", help="print the trace (step 8)")

    evals = commands.add_parser(
        "evals", help="run the eval suite; exit code 1 when the release gate is closed"
    )
    evals.add_argument(
        "--broken", action="store_true", help="use the edited prompt of step 10"
    )

    args = parser.parse_args(argv)

    if args.command == "demo":
        DEMOS[args.step]()
        return 0

    if args.command == "ask":
        bot = build_assistant(args.step)
        reply = bot.ask(args.question, SAMPLE_USERS[args.user])
        print(reply.text)
        if args.explain and bot.tracer.traces:
            print()
            print(textwrap.indent(bot.tracer.traces[-1].explain(), "  "))
        return 0

    result = run_with_template(BROKEN_TEMPLATE if args.broken else None)
    print(format_report(result))
    return 0 if gate(result) else 1


if __name__ == "__main__":
    raise SystemExit(main())
