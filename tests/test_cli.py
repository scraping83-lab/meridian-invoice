import json

import pytest

from meridian_invoice import __version__
from meridian_invoice.cli import main


@pytest.fixture()
def csv_file(tmp_path):
    path = tmp_path / "items.csv"
    path.write_text(
        "client,description,quantity,unit_price\n"
        "Dana Price,Interview strategy,2,120.00\n"
        "Dana Price,Resume review,1,80.00\n"
        "Lena Ortiz,Leadership session,1,95.00\n",
        encoding="utf-8",
    )
    return path


def test_generate_writes_invoices_and_prints_a_summary(csv_file, tmp_path, capsys):
    out = tmp_path / "out"
    assert main(["generate", "--input", str(csv_file), "--out", str(out)]) == 0
    printed = capsys.readouterr().out
    assert "wrote 2 invoice(s)" in printed
    assert "Dana Price: $320.00" in printed
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert summary == {"Dana Price": "320.00", "Lena Ortiz": "95.00"}


def test_generate_applies_the_tax_rate(csv_file, tmp_path, capsys):
    out = tmp_path / "out"
    main(["generate", "--input", str(csv_file), "--out", str(out), "--tax-rate", "0.1"])
    assert "Dana Price: $352.00" in capsys.readouterr().out


def test_generate_reports_a_missing_input_file(tmp_path, capsys):
    assert main(["generate", "--input", str(tmp_path / "nope.csv"), "--out", str(tmp_path)]) == 2
    assert "error:" in capsys.readouterr().err

def test_summary_command_prints_totals_and_a_grand_total(csv_file, tmp_path, capsys):
    out = tmp_path / "out"
    main(["generate", "--input", str(csv_file), "--out", str(out)])
    capsys.readouterr()
    assert main(["summary", "--out", str(out)]) == 0
    printed = capsys.readouterr().out
    assert "Dana Price: $320.00" in printed
    assert "Total: $415.00" in printed
    
def test_version_flag_prints_the_package_version(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["--version"])
    assert excinfo.value.code == 0
    assert __version__ in capsys.readouterr().out
