# Architecture
- `models.py` — `Transaction` (frozen, validated) + amount/date parsing (US and pt-BR formats, parenthesised debits, currency symbols). Money is always `Decimal`, never float.
- `parser.py` — CSV ingestion with header aliases in English and Portuguese, single-amount or debit/credit layouts, per-line error collection (bad rows are skipped with a warning, never silently).
- `categorize.py` — keyword rules (built-in EN/PT set) or a strict custom JSON rules file.
- `analyze.py` — monthly summary, category totals, top expenses, recurring detection (same description across months), per-category anomaly detection (mean + sigma), budget checks.
- `report.py` — text, JSON and HTML reports (HTML output is escaped).
- `cli.py` — argparse CLI, clean `error:` messages on stderr, exit codes 0 (ok), 1 (budgets exceeded / duplicates found), 2 (usage or input error).
No network, no telemetry, no third-party runtime dependencies: your financial data never leaves the machine.
