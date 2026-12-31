# Invoice Draft Kit

Turn a CSV of line items into a single printable HTML file. Each invoice starts on a fresh page when printed. Rows with the same invoice ID stay together even when they appear far apart in the CSV.

## Try the demo

Run these commands from the repository folder. The script uses only the Python standard library and was tested with Python 3.12.16.

```sh
python3 app.py
```

```text
Wrote 2 draft(s) to drafts.html
```

Open `drafts.html` in a browser and use Print Preview to review both drafts. The embedded synthetic example produces these totals.

| Invoice | Customer | Line amounts | Total |
| --- | --- | ---: | ---: |
| D-101 | Example Studio | 90.30 + 0.30 | **90.60** |
| D-102 | Sample & Co | 25.00 | **25.00** |

## Use your own CSV

Save this example as `items.csv` in UTF-8. Keep the header and column order exactly as shown.

```csv
invoice_id,customer,description,quantity,unit_price
D-101,Example Studio,Layout design,2,45.15
D-102,Sample & Co,Print review,1,25.00
D-101,Example Studio,Proof copies,3,0.10
```

```sh
python3 app.py items.csv -o review.html
```

The output matches the built-in demo. Choose a new `.html` filename for each run because the script refuses to overwrite existing files.

- Fill all five fields. Quote descriptions containing commas, such as `"Paper, A4"`.
- Use one customer name per invoice ID. Names and IDs are case-sensitive. Surrounding whitespace is trimmed.
- Enter quantities as positive whole numbers with up to nine digits and no leading zeros.
- Enter nonnegative prices with up to 12 whole digits and up to two decimal places. Omit currency symbols and thousands separators.

## Accuracy and limits

[The generator](app.py) calculates totals in integer hundredths and escapes invoice IDs, customer names and descriptions before inserting them into HTML. It runs offline. Keep private CSVs and generated drafts outside the public repository.

Use a single currency throughout. The drafts omit currency labels, taxes, discounts and payment processing. Every input row counts, including duplicates. Review the results before sharing.

## Tests

```sh
python3 -m unittest -v
```

All seven [tests](test_app.py) passed locally. They cover interleaved rows, large totals, HTML escaping, customer conflicts, invalid numbers, malformed CSV and file overwrite protection.

## Project disclosure

This is an AI-assisted portfolio demo using synthetic data. A scheduled automation published the code, tests and documentation to GitHub.
