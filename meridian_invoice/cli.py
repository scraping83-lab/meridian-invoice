"""Command line entry point: meridian-invoice generate --input FILE --out DIR [--tax-rate 0.08] [--currency $]"""

import argparse
import sys

from decimal import Decimal
from . import __version__
from .core import parse_csv, read_summary, write_invoices


def build_parser():
    parser = argparse.ArgumentParser(prog="meridian-invoice", description="Generate invoice files from a CSV of line items.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    generate = sub.add_parser("generate", help="write one invoice per client from a CSV")
    generate.add_argument("--input", required=True, help="CSV with columns client, description, quantity, unit_price")
    generate.add_argument("--out", required=True, help="output directory")
    generate.add_argument("--tax-rate", default="0", help="tax rate as a decimal, e.g. 0.08")
    generate.add_argument("--currency", default="$", help="currency symbol prefix")
    generate.add_argument("--date", default=None, help="invoice date printed on each invoice, e.g. 2026-12-01")
    summary = sub.add_parser("summary", help="print the totals from a previous generate run")
    summary.add_argument("--out", required=True, help="directory holding summary.json")
    summary.add_argument("--currency", default="$", help="currency symbol prefix")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "generate":
        try:
            invoices = parse_csv(args.input, args.tax_rate)
        except (OSError, ValueError, KeyError) as error:
            print(f"error: {error}", file=sys.stderr)
            return 2
        summary = write_invoices(invoices, args.out, args.currency, args.date)
        print(f"wrote {len(summary)} invoice(s) to {args.out}")
        for client, total in sorted(summary.items()):
            print(f"  {client}: {args.currency}{total}")

    if args.command == "summary":
        try:
            summary = read_summary(args.out)
        except (OSError, ValueError) as error:
            print(f"error: {error}", file=sys.stderr)
            return 2
        grand_total = Decimal("0")
        for client, total in sorted(summary.items()):
            print(f"  {client}: {args.currency}{total}")
            grand_total += Decimal(total)
        print(f"Total: {args.currency}{grand_total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
