
from __future__ import annotations
from decimal import Decimal
from collections import defaultdict
import statistics
ZERO=Decimal("0")
def monthly_summary(txns):
    out={}
    for t in txns:
        m=out.setdefault(t.month,{"month":t.month,"income":ZERO,"expenses":ZERO,"net":ZERO,"count":0})
        if t.amount>0: m["income"]+=t.amount
        elif t.amount<0: m["expenses"]+=-t.amount
        m["count"]+=1
    for m in out.values(): m["net"]=m["income"]-m["expenses"]
    return [out[k] for k in sorted(out)]
def category_totals(txns, kind="expense"):
    tot=defaultdict(lambda: ZERO); cnt=defaultdict(int)
    for t in txns:
        if kind=="expense" and t.amount<0: tot[t.category]+=-t.amount; cnt[t.category]+=1
        elif kind=="income" and t.amount>0: tot[t.category]+=t.amount; cnt[t.category]+=1
        elif kind=="all": tot[t.category]+=t.amount; cnt[t.category]+=1
    return sorted(({"category":k,"total":v,"count":cnt[k]} for k,v in tot.items()), key=lambda r:-abs(r["total"]))
def top_expenses(txns, n=10):
    if n<1: raise ValueError("n must be >= 1")
    return sorted((t for t in txns if t.amount<0), key=lambda t:t.amount)[:n]
def recurring(txns, min_occurrences=3):
    if min_occurrences<2: raise ValueError("min_occurrences must be >= 2")
    groups=defaultdict(list)
    for t in txns:
        key=(" ".join(t.description.lower().split())[:60], t.category)
        groups[key].append(t)
    out=[]
    for (desc,cat),items in groups.items():
        months={t.month for t in items}
        if len(items)>=min_occurrences and len(months)>=min(2,min_occurrences):
            total=sum((t.amount for t in items),ZERO)
            out.append({"description":items[0].description,"category":cat,"occurrences":len(items),"months":len(months),"total":total,"average":total/len(items),"last":max(t.date for t in items).isoformat()})
    return sorted(out,key=lambda r:-r["occurrences"])
def anomalies(txns, sigma=2.0):
    import math
    if not math.isfinite(sigma) or sigma<=0: raise ValueError("sigma must be a finite number > 0")
    by_cat=defaultdict(list)
    for t in txns:
        if t.amount<0: by_cat[t.category].append(t)
    out=[]
    for cat,items in by_cat.items():
        if len(items)<4: continue
        vals=[float(-t.amount) for t in items]; mean=statistics.fmean(vals); sd=statistics.pstdev(vals)
        if sd==0: continue
        for t,v in zip(items,vals):
            if v>mean+sigma*sd: out.append({"date":t.date.isoformat(),"description":t.description,"category":cat,"amount":t.amount,"category_mean":round(mean,2),"sigma_distance":round((v-mean)/sd,2)})
    return sorted(out,key=lambda r:-r["sigma_distance"])
def check_budgets(txns, budgets):
    if not isinstance(budgets,dict): raise ValueError("budgets must be an object {category: monthly_limit}")
    limits={}
    for k,v in budgets.items():
        if isinstance(v,bool): raise ValueError(f"invalid budget for {k!r}: {v!r}")
        try: lim=Decimal(str(v))
        except Exception: raise ValueError(f"invalid budget for {k!r}: {v!r}")
        if not lim.is_finite(): raise ValueError(f"invalid budget for {k!r}: {v!r}")
        if lim<0: raise ValueError(f"budget for {k!r} must not be negative")
        limits[str(k)]=lim
    per=defaultdict(lambda: ZERO)
    for t in txns:
        if t.amount<0: per[(t.month,t.category)]+=-t.amount
    out=[]
    for (month,cat),spent in sorted(per.items()):
        if cat in limits:
            lim=limits[cat]; pct=float(spent/lim*100) if lim>0 else (100.0 if spent>0 else 0.0)
            out.append({"month":month,"category":cat,"spent":spent,"limit":lim,"remaining":lim-spent,"percent_used":round(pct,1),"over":spent>lim})
    return out
