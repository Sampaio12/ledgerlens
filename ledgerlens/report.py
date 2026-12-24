
from __future__ import annotations
import html, json
from decimal import Decimal
def _jsonable(o):
    if isinstance(o,Decimal): return float(o)
    raise TypeError(str(type(o)))
def to_json(data): return json.dumps(data,default=_jsonable,ensure_ascii=False,indent=2)
def summary_text(months, cats):
    lines=["LedgerLens — Monthly summary","="*44]
    for m in months: lines.append(f"{m['month']}  income {m['income']:>12}  expenses {m['expenses']:>12}  net {m['net']:>12}  ({m['count']} txns)")
    lines+=["","Spending by category","-"*44]
    for c in cats: lines.append(f"{c['category']:<20} {c['total']:>12}  ({c['count']} txns)")
    return "\n".join(lines)
def to_html(months, cats, title="LedgerLens report"):
    rows="".join(f"<tr><td>{html.escape(m['month'])}</td><td>{m['income']}</td><td>{m['expenses']}</td><td>{m['net']}</td><td>{m['count']}</td></tr>" for m in months)
    crows="".join(f"<tr><td>{html.escape(c['category'])}</td><td>{c['total']}</td><td>{c['count']}</td></tr>" for c in cats)
    return f"<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>{html.escape(title)}</title></head><body><h1>{html.escape(title)}</h1><h2>Monthly</h2><table><tr><th>Month</th><th>Income</th><th>Expenses</th><th>Net</th><th>Txns</th></tr>{rows}</table><h2>Categories</h2><table><tr><th>Category</th><th>Total</th><th>Txns</th></tr>{crows}</table></body></html>"
