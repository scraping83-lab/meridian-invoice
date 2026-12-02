"""Invoice math and file rendering. Pure Python, no third-party dependencies."""

import csv
import json
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path


@dataclass
class LineItem:
    description: str
    quantity: int
    unit_price: Decimal

    def amount(self):
        return (Decimal(self.quantity) * self.unit_price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@dataclass
class Invoice:
    client: str
    items: list = field(default_factory=list)
    tax_rate: Decimal = Decimal("0")

    def subtotal(self):
        return sum((item.amount() for item in self.items), Decimal("0")).quantize(Decimal("0.01"))

    def tax(self):
        return (self.subtotal() * self.tax_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def total(self):
        return self.subtotal() + self.tax()


def parse_rows(rows):
    """Group CSV rows (client, description, quantity, unit_price) into one Invoice per client."""
    invoices = {}
    for row in rows:
        client = row["client"].strip()
        if not client:
            raise ValueError("client is required")
        quantity = int(row["quantity"])
        if quantity <= 0:
            raise ValueError(f"quantity must be positive for {row['description']!r}")
        unit_price = Decimal(row["unit_price"])
        if unit_price < 0:
            raise ValueError(f"unit price cannot be negative for {row['description']!r}")
        invoice = invoices.setdefault(client, Invoice(client))
        invoice.items.append(LineItem(row["description"].strip(), quantity, unit_price))
    return list(invoices.values())


def parse_csv(path, tax_rate="0"):
    with open(path, newline="", encoding="utf-8") as handle:
        invoices = parse_rows(csv.DictReader(handle))
    for invoice in invoices:
        invoice.tax_rate = Decimal(str(tax_rate))
    return invoices


def slugify(client):
    return "".join(ch if ch.isalnum() else "-" for ch in client.lower()).strip("-")


def render_invoice(invoice, currency="$", date=None):
    lines = [f"# Invoice for {invoice.client}"]
    if date:
        lines.append(f"Date: {date}")
    lines += ["", "| Description | Qty | Unit price | Amount |", "|---|---|---|---|"]
    for item in invoice.items:
        lines.append(f"| {item.description} | {item.quantity} | {currency}{item.unit_price} | {currency}{item.amount()} |")
    lines += ["", f"Subtotal: {currency}{invoice.subtotal()}", f"Tax ({invoice.tax_rate}%): {currency}{invoice.tax()}", f"**Total: {currency}{invoice.total()}**", ""]
    return "\n".join(lines)
    
def read_summary(out_dir):
    """ Return {client: total} from a summary.json written by a previous run."""
    return json.loads((Path(out_dir)/ "summary.json").read_text(encoding="utf-8"))
    

def write_invoices(invoices, out_dir, currency="$", date=None):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    summary = {}
    for invoice in invoices:
        (out / f"{slugify(invoice.client)}.md").write_text(render_invoice(invoice, currency, date), encoding="utf-8")
        summary[invoice.client] = str(invoice.total())
    (out / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return summary
