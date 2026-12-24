
from __future__ import annotations
import csv, io
from .models import Transaction, parse_amount, parse_date
from .categorize import categorize
ALIASES={"date":["date","data","transaction date","posted"],"description":["description","descricao","description ","memo","historico","details"],"amount":["amount","valor","value"],"debit":["debit","debito","saida"],"credit":["credit","credito","entrada"]}
def _norm(s): return str(s).strip().lower()
def _find(header, names):
    low=[_norm(h) for h in header]
    for n in names:
        if n in low: return low.index(n)
    return None
def parse_csv_text(text, rules=None):
    if not isinstance(text,str): raise ValueError("input must be text")
    first_line=next((ln for ln in text.splitlines() if ln.strip()), "")
    delimiter=";" if first_line.count(";")>first_line.count(",") else ","
    reader=csv.reader(io.StringIO(text), delimiter=delimiter)
    rows=[r for r in reader if any(c.strip() for c in r)]
    if not rows: raise ValueError("empty CSV: no header row")
    header=rows[0]
    di=_find(header,ALIASES["date"]); desc_i=_find(header,ALIASES["description"]); amt_i=_find(header,ALIASES["amount"])
    deb_i=_find(header,ALIASES["debit"]); cred_i=_find(header,ALIASES["credit"])
    if di is None or desc_i is None: raise ValueError("CSV must have a date column and a description column (aliases: date/data, description/descricao/memo)")
    if amt_i is None and deb_i is None and cred_i is None: raise ValueError("CSV must have an amount column (amount/valor) or debit+credit columns")
    txns=[]; errors=[]
    for idx,row in enumerate(rows[1:], start=2):
        try:
            if max(di,desc_i)<len(row): pass
            if len(row)<=max(di,desc_i): raise ValueError("row has fewer columns than the header")
            date=parse_date(row[di]); desc=row[desc_i].strip()
            if amt_i is not None:
                if len(row)<=amt_i: raise ValueError("missing amount")
                amount=parse_amount(row[amt_i])
            else:
                deb_raw=row[deb_i].strip() if deb_i is not None and len(row)>deb_i else ""
                cred_raw=row[cred_i].strip() if cred_i is not None and len(row)>cred_i else ""
                if deb_raw and cred_raw: raise ValueError("row has both debit and credit filled")
                amount=None
                if deb_raw:
                    d=parse_amount(deb_raw)
                    if d<0: raise ValueError("debit must not be negative")
                    amount=-d
                if cred_raw:
                    c=parse_amount(cred_raw)
                    if c<0: raise ValueError("credit must not be negative")
                    amount=c
                if amount is None: raise ValueError("row has neither debit nor credit")
            txns.append(Transaction(date=date,description=desc,amount=amount,category=categorize(desc,rules),source_line=idx))
        except ValueError as e: errors.append(f"line {idx}: {e}")
    return txns, errors
def load_csv(path, rules=None):
    with open(path,encoding="utf-8-sig",newline="") as f: text=f.read()
    return parse_csv_text(text, rules=rules)
def find_duplicates(txns):
    seen={}; dups=[]
    for t in txns:
        if t.fingerprint in seen: dups.append(t)
        else: seen[t.fingerprint]=t
    return dups
