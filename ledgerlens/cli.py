
from __future__ import annotations
import argparse, json, sys
from . import __version__
from .parser import load_csv, find_duplicates
from .categorize import load_rules
from .analyze import monthly_summary, category_totals, top_expenses, recurring, anomalies, check_budgets
from .report import to_json, summary_text, to_html

def _load(args):
    rules=load_rules(args.rules) if getattr(args,"rules",None) else None
    txns,errors=load_csv(args.file, rules=rules)
    for e in errors: print(f"warning: skipped {e}", file=sys.stderr)
    if not txns: raise ValueError("no valid transactions found in file")
    return txns

def build_parser():
    p=argparse.ArgumentParser(prog="ledgerlens", description="Local personal-finance analyzer for CSV bank statements. 100% offline.")
    p.add_argument("--version", action="version", version=f"ledgerlens {__version__}")
    sub=p.add_subparsers(dest="cmd", required=True)
    def base(name, **kw):
        s=sub.add_parser(name, **kw); s.add_argument("file"); s.add_argument("--rules"); return s
    base("summary", help="monthly summary + category totals")
    s=base("report", help="full report"); s.add_argument("--format", choices=["text","json","html"], default="text"); s.add_argument("--output")
    s=base("top", help="largest expenses"); s.add_argument("--n", type=int, default=10)
    s=base("recurring", help="recurring charges"); s.add_argument("--min", type=int, default=3)
    s=base("anomalies", help="unusual spending per category"); s.add_argument("--sigma", type=float, default=2.0)
    s=base("budgets", help="check monthly category budgets from a JSON file"); s.add_argument("--budgets", required=True)
    base("duplicates", help="exact duplicate transactions")
    return p

def main(argv=None):
    args=build_parser().parse_args(argv)
    try:
        txns=_load(args)
        if args.cmd=="summary":
            print(summary_text(monthly_summary(txns), category_totals(txns)))
        elif args.cmd=="report":
            data={"months":monthly_summary(txns),"categories":category_totals(txns),"recurring":recurring(txns),"anomalies":anomalies(txns)}
            out=to_json(data) if args.format=="json" else (to_html(data["months"],data["categories"]) if args.format=="html" else summary_text(data["months"],data["categories"]))
            if args.output:
                with open(args.output,"w",encoding="utf-8") as f: f.write(out+"\n")
                print(f"report written to {args.output}")
            else: print(out)
        elif args.cmd=="top":
            for t in top_expenses(txns,args.n): print(f"{t.date}  {t.amount:>12}  {t.category:<18} {t.description}")
        elif args.cmd=="recurring":
            rows=recurring(txns,args.min)
            if not rows: print("no recurring transactions found")
            for r in rows: print(f"{r['occurrences']}x  avg {r['average']}  last {r['last']}  {r['description']}")
        elif args.cmd=="anomalies":
            rows=anomalies(txns,args.sigma)
            if not rows: print("no anomalies found")
            for r in rows: print(f"{r['date']}  {r['amount']:>12}  {r['category']:<18} {r['description']}  ({r['sigma_distance']} sigma above mean {r['category_mean']})")
        elif args.cmd=="budgets":
            with open(args.budgets,encoding="utf-8") as f: budgets=json.load(f)
            rows=check_budgets(txns,budgets)
            if not rows: print("no budgeted categories found in data")
            for r in rows: print(f"{r['month']}  {r['category']:<20} spent {r['spent']} / {r['limit']}  ({r['percent_used']}%)" + ("  OVER BUDGET" if r["over"] else ""))
            if any(r["over"] for r in rows): return 1
        elif args.cmd=="duplicates":
            dups=find_duplicates(txns)
            if not dups: print("no duplicates found")
            for t in dups: print(f"duplicate line {t.source_line}: {t.date} {t.amount} {t.description}")
            if dups: return 1
        return 0
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr); return 2
if __name__=="__main__": sys.exit(main())
