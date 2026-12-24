# LedgerLens

![LedgerLens banner](assets/banner.svg)

**Your bank statement, understood — 100% offline.** LedgerLens turns a CSV bank
statement into a clear picture of your money: monthly income vs. expenses,
spending by category, recurring charges, unusual spending and budget checks.
No account, no cloud, no tracking — your financial data never leaves your machine.

Version **1.0.0** · Python ≥ 3.10 · **zero runtime dependencies** (standard library only) · MIT

## Who it is for
Anyone who gets a CSV statement from their bank and wants answers without
uploading their finances to a website: *Where did the money go? What do I pay
every month? Did anything unusual happen? Am I over budget?*

## Install
```bash
pip install .
ledgerlens --version   # ledgerlens 1.0.0
```
Or run without installing: `python -m ledgerlens ...` from the project folder.

## Quick start
```bash
ledgerlens summary   examples/statement.csv
ledgerlens top       examples/statement.csv --n 5
ledgerlens recurring examples/statement.csv --min 2
ledgerlens anomalies examples/statement.csv
ledgerlens budgets   examples/statement.csv --budgets examples/budgets.example.json
ledgerlens duplicates examples/statement.csv
ledgerlens report    examples/statement.csv --format json
ledgerlens report    examples/statement.csv --format html --output report.html
```

Real output of `ledgerlens summary examples/statement.csv`:
```
LedgerLens — Monthly summary
============================================
2026-11  income      5200.00  expenses      3615.15  net      1584.85  (9 txns)
2026-12  income      5200.00  expenses      3381.00  net      1819.00  (8 txns)

Spending by category
--------------------------------------------
Housing                   3600.00  (2 txns)
Groceries                 1752.30  (2 txns)
Shopping                   459.90  (1 txns)
... (6 more categories — full output in docs/demo-output.txt)
```

`budgets` prints `OVER BUDGET` lines and exits **1** when a monthly category
limit is exceeded, and `duplicates` exits **1** when exact duplicates exist —
both are designed to work as personal CI gates. Input/usage errors exit **2**
with a clean `error:` message, never a traceback.

## Input format
Any CSV with a date column, a description column and either one amount column
or debit+credit columns. Headers are recognised in English and Portuguese
(`date`/`data`, `description`/`descricao`/`memo`, `amount`/`valor`,
`debit`/`debito`, `credit`/`credito`). Amounts accept `1234.56`, `1,234.56`,
pt-BR `1.234,56`, currency symbols and `(42.10)` for debits. Dates accept
`YYYY-MM-DD`, `DD/MM/YYYY` (tried first for slash dates), `MM/DD/YYYY`,
`YYYY/MM/DD` and `DD-MM-YYYY`. Semicolon-delimited CSVs (common in Brazilian
bank exports) are detected automatically. Bad rows are skipped with a warning that names
the line — never silently. Money is handled as `Decimal`, never float.

## Categorisation
Built-in keyword rules (English + Portuguese) cover Groceries, Dining,
Transport, Housing, Utilities, Health, Entertainment, Shopping, Salary,
Education, Travel, Fees and Transfer. Override them with your own rules file:
```bash
ledgerlens summary statement.csv --rules examples/rules.example.json
```

## How it works
See [docs/architecture.md](docs/architecture.md). Recurring detection groups
the same description across different months; anomaly detection flags expenses
more than *sigma* standard deviations above their category mean (needs ≥ 4
expenses in the category).

## Tests
```bash
pip install pytest
python -m pytest tests -q
```
Full test matrix in [TESTES.md](TESTES.md).

## Português
O LedgerLens analisa extratos bancários em CSV 100% offline: resumo mensal,
gastos por categoria, cobranças recorrentes, anomalias e controle de orçamento
por categoria. Cabeçalhos e valores em formato brasileiro (`data,descricao,valor`,
`1.234,56`) são aceitos nativamente.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Security: [SECURITY.md](SECURITY.md).

## License
MIT © Marcelo Sampaio
