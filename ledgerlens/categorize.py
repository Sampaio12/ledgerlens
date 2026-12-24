
from __future__ import annotations
import json, re
DEFAULT_RULES=[
 ("Groceries",["mercado","supermarket","grocery","carrefour","atacadao","whole foods","trader joe"]),
 ("Dining",["restaurante","restaurant","ifood","ubereats","pizza","burger","cafe","coffee","starbucks"]),
 ("Transport",["uber","99app","gasolina","fuel","shell","metro","bus","parking","estacionamento"]),
 ("Housing",["aluguel","rent","condominio","mortgage"]),
 ("Utilities",["energia","electric","agua","water bill","internet","vivo","claro","tim ","copel","sabesp"]),
 ("Health",["farmacia","pharmacy","hospital","clinic","dentist","gym","academia"]),
 ("Entertainment",["netflix","spotify","cinema","steam","prime video","disney"]),
 ("Shopping",["amazon","mercado livre","shopee","aliexpress","magazine"]),
 ("Salary",["salario","salary","payroll","folha de pagamento"]),
 ("Education",["curso","course","udemy","coursera","faculdade","tuition"]),
 ("Travel",["airbnb","booking","latam","gol linhas","azul linhas","hotel"]),
 ("Fees",["tarifa","fee","juros","interest charge","anuidade"]),
 ("Transfer",["pix enviado","pix recebido","ted","transferencia","transfer"]),
]
def load_rules(path=None):
    if path is None: return list(DEFAULT_RULES)
    with open(path,encoding="utf-8") as f: data=json.load(f)
    if not isinstance(data,dict): raise ValueError("rules file must be a JSON object {category: [keywords]}")
    rules=[]
    for cat,kws in data.items():
        if not isinstance(cat,str) or not cat.strip(): raise ValueError("rule category must be a non-empty string")
        if not isinstance(kws,list) or not all(isinstance(k,str) and k.strip() for k in kws): raise ValueError(f"keywords for {cat!r} must be a list of non-empty strings")
        rules.append((cat.strip(),[k.lower() for k in kws]))
    return rules
def categorize(description, rules=None):
    text=str(description).lower()
    for cat,kws in (rules if rules is not None else DEFAULT_RULES):
        if any(k in text for k in kws): return cat
    return "Uncategorized"
