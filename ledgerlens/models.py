
from __future__ import annotations
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
import datetime, hashlib, re

def parse_amount(raw) -> Decimal:
    if isinstance(raw, Decimal): return raw
    s=str(raw).strip()
    if not s: raise ValueError("empty amount")
    # support "1.234,56" (pt-BR) and "1,234.56" / "-42.10" / "(42.10)" for debit
    neg=False
    if s.startswith("(") and s.endswith(")"): neg=True; s=s[1:-1].strip()
    s=s.replace("R$","").replace("$","").strip()
    if s.startswith("+"): s=s[1:]
    if s.startswith("-"): neg=True; s=s[1:]
    if s.startswith(("-","+")): raise ValueError(f"invalid amount: {raw!r}")
    if "e" in s.lower(): raise ValueError(f"invalid amount (exponent notation not accepted): {raw!r}")
    if "," in s and "." in s:
        if s.rfind(",")>s.rfind("."): s=s.replace(".","").replace(",",".")
        else: s=s.replace(",","")
    elif "," in s: s=s.replace(",",".")
    try: v=Decimal(s)
    except InvalidOperation: raise ValueError(f"invalid amount: {raw!r}")
    if not v.is_finite(): raise ValueError(f"invalid amount (not finite): {raw!r}")
    return -v if neg else v

def parse_date(raw) -> datetime.date:
    s=str(raw).strip()
    for fmt in ("%Y-%m-%d","%d/%m/%Y","%m/%d/%Y","%Y/%m/%d","%d-%m-%Y"):
        try: return datetime.datetime.strptime(s,fmt).date()
        except ValueError: pass
    raise ValueError(f"invalid date: {raw!r} (expected YYYY-MM-DD or DD/MM/YYYY)")

@dataclass(frozen=True)
class Transaction:
    date: datetime.date
    description: str
    amount: Decimal
    category: str="Uncategorized"
    source_line: int=0
    def __post_init__(self):
        if not isinstance(self.date, datetime.date): raise ValueError("date must be a date")
        if not str(self.description).strip(): raise ValueError("description must not be empty")
        if len(str(self.description))>500: raise ValueError("description too long (max 500)")
        if not isinstance(self.amount, Decimal): raise ValueError("amount must be Decimal")
    @property
    def is_expense(self): return self.amount<0
    @property
    def is_income(self): return self.amount>0
    @property
    def month(self): return self.date.strftime("%Y-%m")
    @property
    def fingerprint(self):
        raw=f"{self.date.isoformat()}|{self.description.strip().lower()}|{format(self.amount.normalize(),'f')}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]
