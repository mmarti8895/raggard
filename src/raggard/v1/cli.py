"""Validate a v1 request from stdin without submitting or echoing it."""

import argparse
import json
import sys

from .interfaces import from_cli
from .operations import OPERATIONS
from .records import BudgetLimits


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="+")
    parser.add_argument("--resource")
    parser.add_argument("--expected-revision")
    args = parser.parse_args()
    try:
        request = from_cli(
            args.command,
            sys.stdin.buffer.read(65537),
            resource=args.resource,
            revision=args.expected_revision,
        )
        request.limits(BudgetLimits())
    except ValueError:
        print("Invalid request", file=sys.stderr)
        return 2
    operation = OPERATIONS.get(request.operation)
    print(
        json.dumps(
            {
                "validated": True,
                "operation": request.operation,
                "path": operation.path if operation else None,
                "method": operation.method if operation else None,
            }
        )
    )
    return 0
