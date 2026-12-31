"""Turn UTF-8 CSV line items into one printable HTML file of invoice drafts."""
import argparse
import csv
import io
import re
from html import escape
from pathlib import Path

HEADER = "invoice_id,customer,description,quantity,unit_price"
DEMO = HEADER + """
D-101,Example Studio,Layout design,2,45.15
D-102,Sample & Co,Print review,1,25.00
D-101,Example Studio,Proof copies,3,0.10
"""


def money(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def read_items(source):
    """Group even nonadjacent rows. Store prices as integer hundredths."""
    reader = csv.reader(source, strict=True)
    if next(reader, None) != HEADER.split(","):
        raise ValueError(f"Expected columns in this order: {HEADER}")
    groups = {}
    for row in reader:
        where = f"Line {reader.line_num}"
        if len(row) != 5 or not all(field.strip() for field in row):
            raise ValueError(f"{where}: expected five nonempty fields")
        key, customer, description, qty, price = map(str.strip, row)
        if not re.fullmatch(r"[1-9][0-9]{0,8}", qty):
            raise ValueError(f"{where}: quantity must be 1 to 999999999")
        if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,2})?", price):
            raise ValueError(f"{where}: invalid nonnegative unit price")
        whole, _, fraction = price.partition(".")
        cents = int(whole) * 100 + int(fraction.ljust(2, "0"))
        name, items = groups.setdefault(key, (customer, []))
        if name != customer:
            raise ValueError(f"{where}: conflicting customers for one invoice")
        items.append((description, int(qty), cents))
    if not groups:
        raise ValueError("No line items")
    return groups


def render(groups):
    parts = ["""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Invoice drafts</title>
<style>
body{font:16px/1.5 system-ui;color:#142d38;background:#eef3f4;margin:0}
article{max-width:48rem;margin:2rem auto;padding:5%;background:white;overflow-wrap:anywhere}
header{color:#086358;font-weight:bold;letter-spacing:.12em}
table{width:100%;border-collapse:collapse;margin-top:2rem;font-variant-numeric:tabular-nums}
th,td{padding:.6em .25em;text-align:right;border-bottom:1px solid #cad9dc}
th:first-child,td:first-child{text-align:left}
tfoot{color:#086358;font-weight:bold}
@media print{body{background:white}article{margin:0;padding:0}
article+article{break-before:page}tr{break-inside:avoid}tfoot{display:table-row-group}}
</style></head><body>"""]
    for key, (customer, items) in groups.items():
        parts.append(f"""<article><header>INVOICE DRAFT</header>
<h1>{escape(key)}</h1><p>Bill to <strong>{escape(customer)}</strong></p>
<table><thead><tr><th>Description</th><th>Qty</th><th>Unit price</th>
<th>Amount</th></tr></thead><tbody>""")
        total = 0
        for description, qty, cents in items:
            amount = qty * cents
            total += amount
            parts.append(f"<tr><td>{escape(description)}</td><td>{qty}</td>"
                         f"<td>{money(cents)}</td><td>{money(amount)}</td></tr>")
        parts.append(f"""</tbody><tfoot><tr><th colspan="3">Total</th>
<td>{money(total)}</td></tr></tfoot></table>
<p>Draft for review only. No tax calculation.</p></article>""")
    return "\n".join(parts + ["</body></html>"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", nargs="?", type=Path, help="Omit for synthetic demo")
    parser.add_argument("-o", "--output", type=Path, default=Path("drafts.html"))
    args = parser.parse_args()
    if args.output.suffix.lower() != ".html":
        parser.error("Choose an .html output path")
    try:
        with (args.csv_path.open(encoding="utf-8-sig", newline="")
              if args.csv_path else io.StringIO(DEMO)) as source:
            groups = read_items(source)
        page = render(groups)
        with args.output.open("x", encoding="utf-8") as target:
            target.write(page)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(f"Wrote {len(groups)} draft(s) to {args.output}")


if __name__ == "__main__":
    main()
