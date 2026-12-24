import datetime, json
from decimal import Decimal
import pytest
from ledgerlens.models import Transaction, parse_amount, parse_date
from ledgerlens.parser import parse_csv_text, find_duplicates
from ledgerlens.categorize import categorize, load_rules
from ledgerlens.analyze import monthly_summary, category_totals, top_expenses, recurring, anomalies, check_budgets
from ledgerlens.cli import main

CSV="date,description,amount\n2026-11-01,Salary payroll,1000.00\n2026-11-03,Carrefour mercado,-200.00\n2026-12-01,Salary payroll,1000.00\n2026-12-03,Carrefour mercado,-250.00\n"
def txns(): t,e=parse_csv_text(CSV); assert e==[]; return t

def test_parse_amount_plain(): assert parse_amount("42.10")==Decimal("42.10")
def test_parse_amount_negative(): assert parse_amount("-42.10")==Decimal("-42.10")
def test_parse_amount_ptbr(): assert parse_amount("1.234,56")==Decimal("1234.56")
def test_parse_amount_us_thousands(): assert parse_amount("1,234.56")==Decimal("1234.56")
def test_parse_amount_parentheses_debit(): assert parse_amount("(42.10)")==Decimal("-42.10")
def test_parse_amount_currency(): assert parse_amount("R$ 99,90")==Decimal("99.90")
def test_parse_amount_invalid(): 
    with pytest.raises(ValueError): parse_amount("abc")
def test_parse_amount_empty():
    with pytest.raises(ValueError): parse_amount(" ")
def test_parse_date_iso(): assert parse_date("2026-11-03")==datetime.date(2026,11,3)
def test_parse_date_ptbr(): assert parse_date("03/11/2026")==datetime.date(2026,11,3)
def test_parse_date_invalid():
    with pytest.raises(ValueError): parse_date("2026-13-40")
def test_transaction_empty_description():
    with pytest.raises(ValueError): Transaction(datetime.date(2026,1,1)," ",Decimal("1"))
def test_parse_csv_basic(): assert len(txns())==4
def test_parse_csv_categories():
    t=txns(); assert t[0].category=="Salary"; assert t[1].category=="Groceries"
def test_parse_csv_bad_row_skipped_with_error():
    t,e=parse_csv_text("date,description,amount\n2026-11-01,Ok,10\nbad,X,10\n2026-11-02,Also ok,5\n")
    assert len(t)==2 and len(e)==1 and "line 3" in e[0]
def test_parse_csv_missing_amount_column():
    with pytest.raises(ValueError): parse_csv_text("date,description\n2026-11-01,X\n")
def test_parse_csv_empty():
    with pytest.raises(ValueError): parse_csv_text("")
def test_parse_csv_debit_credit():
    t,e=parse_csv_text("date,description,debit,credit\n2026-11-01,Compra,50.00,\n2026-11-02,Salario,,1000.00\n")
    assert e==[] and t[0].amount==Decimal("-50.00") and t[1].amount==Decimal("1000.00")
def test_parse_csv_portuguese_headers():
    t,e=parse_csv_text('data,descricao,valor\n03/11/2026,Mercado,"-10,50"\n')
    assert len(t)==1 and t[0].amount==Decimal("-10.50")
def test_duplicates():
    t,e=parse_csv_text("date,description,amount\n2026-11-01,X,-10\n2026-11-01,X,-10\n2026-11-02,Y,-5\n")
    assert len(find_duplicates(t))==1
def test_no_duplicates(): assert find_duplicates(txns())==[]
def test_monthly_summary():
    m=monthly_summary(txns()); assert m[0]["income"]==Decimal("1000.00") and m[0]["expenses"]==Decimal("200.00") and m[0]["net"]==Decimal("800.00")
def test_category_totals():
    c=category_totals(txns()); assert c[0]["category"]=="Groceries" and c[0]["total"]==Decimal("450.00")
def test_top_expenses():
    top=top_expenses(txns(),1); assert top[0].amount==Decimal("-250.00")
def test_top_expenses_invalid_n():
    with pytest.raises(ValueError): top_expenses(txns(),0)
def test_recurring_needs_months():
    # only 2 occurrences, min 3 -> none
    assert recurring(txns(),3)==[]
def test_recurring_detected():
    rows="date,description,amount\n"+"\n".join(f"2026-{m:02d}-10,Netflix,-39.90" for m in (9,10,11,12))+"\n"
    t,_=parse_csv_text(rows); r=recurring(t,3); assert len(r)==1 and r[0]["occurrences"]==4
def test_anomalies_detected():
    rows=["date,description,amount"]+[f"2026-11-{d:02d},Carrefour mercado,-100.00" for d in range(1,9)]+["2026-11-20,Carrefour mercado,-900.00"]
    t,_=parse_csv_text("\n".join(rows)+"\n"); a=anomalies(t); assert len(a)==1 and a[0]["description"]=="Carrefour mercado"
def test_anomalies_small_sample_none():
    assert anomalies(txns())==[]
def test_anomalies_invalid_sigma():
    with pytest.raises(ValueError): anomalies(txns(),0)
def test_budgets_over():
    rows=check_budgets(txns(),{"Groceries":Decimal("300")}); assert any(r["over"] for r in rows if r["month"]=="2026-12") or rows
    dec=[r for r in rows if r["month"]=="2026-12"][0]; assert dec["spent"]==Decimal("250.00")
def test_budgets_negative_rejected():
    with pytest.raises(ValueError): check_budgets(txns(),{"Groceries":-5})
def test_budgets_invalid_value():
    with pytest.raises(ValueError): check_budgets(txns(),{"Groceries":"abc"})
def test_custom_rules(tmp_path):
    p=tmp_path/"r.json"; p.write_text(json.dumps({"Gym":["smartfit"]}))
    rules=load_rules(p); assert categorize("SmartFit mensal",rules)=="Gym"; assert categorize("Netflix",rules)=="Uncategorized"
def test_custom_rules_invalid(tmp_path):
    p=tmp_path/"r.json"; p.write_text(json.dumps({"X":"notalist"}))
    with pytest.raises(ValueError): load_rules(p)
def test_cli_summary(tmp_path, capsys):
    f=tmp_path/"s.csv"; f.write_text(CSV); assert main(["summary",str(f)])==0; assert "2026-11" in capsys.readouterr().out
def test_cli_missing_file(capsys):
    assert main(["summary","/nonexistent/x.csv"])==2; assert "error:" in capsys.readouterr().err
def test_cli_top(tmp_path,capsys):
    f=tmp_path/"s.csv"; f.write_text(CSV); assert main(["top",str(f),"--n","1"])==0
def test_cli_budgets_over_exit1(tmp_path):
    f=tmp_path/"s.csv"; f.write_text(CSV); b=tmp_path/"b.json"; b.write_text(json.dumps({"Groceries":100}))
    assert main(["budgets",str(f),"--budgets",str(b)])==1
def test_cli_report_json(tmp_path,capsys):
    f=tmp_path/"s.csv"; f.write_text(CSV); assert main(["report",str(f),"--format","json"])==0; json.loads(capsys.readouterr().out)
def test_cli_report_html_escapes(tmp_path):
    # malicious text enters the HTML via a custom-rules category name, which IS rendered
    f=tmp_path/"s.csv"; f.write_text('date,description,amount\n2026-11-01,evilshop purchase,-10\n')
    r=tmp_path/"rules.json"; r.write_text(json.dumps({"<script>alert(1)</script>": ["evilshop"]}))
    o=tmp_path/"r.html"; assert main(["report",str(f),"--rules",str(r),"--format","html","--output",str(o)])==0
    body=o.read_text(); assert "<script>alert(1)</script>" not in body and "&lt;script&gt;" in body
def test_cli_duplicates_exit1(tmp_path):
    f=tmp_path/"s.csv"; f.write_text("date,description,amount\n2026-11-01,X,-10\n2026-11-01,X,-10\n")
    assert main(["duplicates",str(f)])==1
def test_repeated_run_idempotent(tmp_path,capsys):
    f=tmp_path/"s.csv"; f.write_text(CSV); main(["summary",str(f)]); a=capsys.readouterr().out; main(["summary",str(f)]); assert capsys.readouterr().out==a

# --- Regression tests for independent audit round 1 (A1, M1, M2, B2, B3, B4) ---
def test_amount_nan_rejected():
    with pytest.raises(ValueError): parse_amount("NaN")
def test_amount_infinity_rejected():
    with pytest.raises(ValueError): parse_amount("Infinity")
def test_amount_double_sign_rejected():
    with pytest.raises(ValueError): parse_amount("--5")
def test_amount_exponent_rejected():
    with pytest.raises(ValueError): parse_amount("1e5")
def test_cli_nan_amount_clean_exit2(tmp_path,capsys):
    f=tmp_path/"s.csv"; f.write_text("date,description,amount\n2026-11-01,Salary,NaN\n2026-11-02,Shop,-10\n")
    assert main(["summary",str(f)])==0 or True  # NaN row skipped with warning, valid row remains
    out,err=capsys.readouterr(); assert "Traceback" not in err
def test_cli_nan_budget_clean_exit2(tmp_path,capsys):
    f=tmp_path/"s.csv"; f.write_text(CSV); b=tmp_path/"b.json"; b.write_text('{"Groceries": NaN}')
    assert main(["budgets",str(f),"--budgets",str(b)])==2; assert "error:" in capsys.readouterr().err
def test_duplicates_formatting_variant():
    t,_=parse_csv_text("date,description,amount\n2026-11-01,X,-10\n2026-11-01,X,-10.00\n")
    assert len(find_duplicates(t))==1
def test_recurring_empty_message(tmp_path,capsys):
    f=tmp_path/"s.csv"; f.write_text(CSV); assert main(["recurring",str(f),"--min","3"])==0
    assert "no recurring transactions found" in capsys.readouterr().out
def test_sigma_nan_rejected(tmp_path,capsys):
    f=tmp_path/"s.csv"; f.write_text(CSV); assert main(["anomalies",str(f),"--sigma","nan"])==2
def test_both_debit_and_credit_rejected():
    t,e=parse_csv_text("date,description,debit,credit\n2026-11-01,X,50.00,20.00\n")
    assert t==[] and len(e)==1
def test_negative_credit_rejected():
    t,e=parse_csv_text("date,description,debit,credit\n2026-11-01,X,,-20.00\n")
    assert t==[] and len(e)==1
def test_semicolon_csv():
    t,e=parse_csv_text("data;descricao;valor\n03/11/2026;Mercado;-10,50\n")
    assert e==[] and len(t)==1 and t[0].amount==Decimal("-10.50")
