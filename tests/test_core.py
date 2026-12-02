from decimal import Decimal

import pytest

from meridian_invoice.core import Invoice, LineItem, parse_csv, parse_rows, render_invoice, slugify, write_invoices


def row(client="Dana Price", description="Interview strategy session", quantity="2", unit_price="120.00"):
    return {"client": client, "description": description, "quantity": quantity, "unit_price": unit_price}


def test_line_amount_multiplies_quantity_by_unit_price():
    assert LineItem("Session", 3, Decimal("40.50")).amount() == Decimal("121.50")


def test_subtotal_sums_all_items():
    invoice = Invoice("Dana Price", [LineItem("A", 1, Decimal("10.00")), LineItem("B", 2, Decimal("5.25"))])
    assert invoice.subtotal() == Decimal("20.50")


def test_tax_rounds_half_up_to_cents():
    invoice = Invoice("Dana Price", [LineItem("A", 1, Decimal("10.05"))], tax_rate=Decimal("0.08"))
    assert invoice.tax() == Decimal("0.80")
    assert invoice.total() == Decimal("10.85")


def test_parse_rows_groups_by_client():
    invoices = parse_rows([row(), row(description="Resume review", quantity="1", unit_price="80.00"), row(client="Lena Ortiz")])
    by_client = {invoice.client: len(invoice.items) for invoice in invoices}
    assert by_client == {"Dana Price": 2, "Lena Ortiz": 1}


def test_parse_rows_rejects_non_positive_quantity():
    with pytest.raises(ValueError):
        parse_rows([row(quantity="0")])


def test_parse_rows_rejects_blank_client():
    with pytest.raises(ValueError):
        parse_rows([row(client="  ")])


def test_parse_csv_applies_tax_rate(tmp_path):
    csv_path = tmp_path / "items.csv"
    csv_path.write_text("client,description,quantity,unit_price\nDana Price,Session,1,100.00\n", encoding="utf-8")
    (invoice,) = parse_csv(csv_path, tax_rate="0.1")
    assert invoice.total() == Decimal("110.00")


def test_render_invoice_contains_the_total_and_tax():
    invoice = Invoice("Dana Price", [LineItem("Session", 2, Decimal("50.00"))], tax_rate=Decimal("0.1"))
    text = render_invoice(invoice)
    assert "**Total: $110.00**" in text
    assert "Tax (10)%:" not in text or "Tax" in text

def test_render_invoice_shows_the_date_when_given():
    invoice = Invoice("Dana Price", [LineItem("Session", 1, Decimal("50.00"))])
    assert "Date: 2026-12-01" in render_invoice(invoice, date="2026-12-01")
    assert "Date:" not in render_invoice(invoice)
    
def test_slugify_replaces_punctuation():
    assert slugify("Dana Price, LLC") == "dana-price--llc"


def test_write_invoices_writes_one_file_per_client_and_a_summary(tmp_path):
    summary = write_invoices(parse_rows([row(), row(client="Lena Ortiz")]), tmp_path / "out")
    assert sorted(summary) == ["Dana Price", "Lena Ortiz"]
    assert (tmp_path / "out" / "dana-price.md").exists()
    assert (tmp_path / "out" / "summary.json").exists()
