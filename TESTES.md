# Test matrix — LedgerLens 1.0.0

Suite: `tests/test_ledgerlens.py` (pytest, isolated venv, Python 3.12). Result: **55/55 PASSOU** (43 originais + 12 de regressão da auditoria independente rodada 1).

| ID | Area | Expected | Result |
|----|------|----------|--------|
| T01–T08 | Amount parsing | plain/negative/pt-BR `1.234,56`/US `1,234.56`/parenthesised debit/currency accepted; invalid and empty rejected | PASSOU |
| T09–T11 | Date parsing | ISO and DD/MM/YYYY accepted; invalid date rejected | PASSOU |
| T12 | Model validation | empty description rejected | PASSOU |
| T13–T19 | CSV parser | EN + PT headers, amount or debit/credit layouts, bad row skipped with line-numbered warning, missing amount column and empty file rejected | PASSOU |
| T20–T21 | Duplicates | exact duplicate detected; clean set returns none | PASSOU |
| T22–T25 | Analysis | monthly income/expenses/net exact in Decimal; category totals; top expense; n<1 rejected | PASSOU |
| T26–T27 | Recurring | needs ≥min occurrences across ≥2 months; Netflix ×4 detected | PASSOU |
| T28–T30 | Anomalies | 900 vs mean 100 flagged; small samples ignored; sigma ≤ 0 rejected | PASSOU |
| T31–T33 | Budgets | over-budget flagged with percent; negative/invalid limits rejected | PASSOU |
| T34–T35 | Custom rules | valid JSON rules applied; malformed rules rejected | PASSOU |
| T36–T42 | CLI | summary/top/report JSON parseable; missing file = clean exit 2; budgets over = exit 1; duplicates = exit 1; HTML report generated | PASSOU |
| T43 | Idempotence | repeated `summary` runs produce identical output | PASSOU |

Invalid-input behaviour verified manually: a file whose only row has a non-numeric amount prints `warning: skipped line 2: ...` then `error: no valid transactions found in file`, exit 2 — no traceback.

## Auditoria independente — rodada 1 (FALHOU → corrigido)
- **A1 (Alta):** valores não-finitos (`NaN`/`Infinity`) quebravam a CLI com traceback — corrigido rejeitando não-finitos em `parse_amount` e `check_budgets`.
- **M1:** duplicatas com formatação diferente do valor (`-10` × `-10.00`) não eram detectadas — fingerprint agora normaliza o `Decimal`.
- **M2:** `recurring` sem resultados era silencioso e o quick-start usava `--min 3` sobre um exemplo com máx. 2 ocorrências — agora imprime "no recurring transactions found" e o README usa `--min 2`.
- **B1–B5 (Baixas):** formatos de data documentados por completo; sinal duplo e notação exponencial rejeitados; debit+credit na mesma linha e crédito/débito negativos viram erro de linha; `--sigma nan` rejeitado; CSV com `;` detectado automaticamente; bloco "real output" do README com reticências; teste de escape HTML reescrito para o caminho real (categoria via regras customizadas).
- Re-corrida após correções: **55/55 PASSOU**; reproduções do auditor re-executadas e confirmadas resolvidas.
