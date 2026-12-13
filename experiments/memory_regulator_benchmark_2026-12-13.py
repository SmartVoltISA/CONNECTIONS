#!/usr/bin/env python3
"""Toy benchmark for adaptive memory influence; not a model of human or LLM memory."""
import math, json, csv
from pathlib import Path

def rec(label, age, importance=.5, criticality=0.0, reliability=.8, confirmations=1,
        context="general", validity="open", source_quality=.8):
    return dict(label=label, age=age, importance=importance, criticality=criticality,
                reliability=reliability, confirmations=confirmations, context=context,
                validity=validity, source_quality=source_quality)

def influence(m, policy, query_context="general"):
    if m["context"] not in (query_context, "general") or m["validity"] == "expired":
        return 0.0
    base = m["reliability"] * m["source_quality"]
    if policy == "no_decay":
        temporal, reinforce = 1.0, 1.0
    elif policy == "age_only":
        temporal, reinforce = math.exp(-m["age"] / 25), 1.0
    elif policy == "frequency_only":
        temporal = 1.0
        reinforce = min(1 + math.log1p(m["confirmations"] - 1), 4.0)
    elif policy in ("adaptive", "validity_context"):
        if policy == "adaptive":
            tau = 5 + 70*m["criticality"] + 12*m["importance"]
            temporal = .02 + .98*math.exp(-m["age"]/tau)
            reinforce = min(1 + .12*math.log1p(m["confirmations"]-1), 1.5)
            base *= .25 + .75*m["importance"]
            if m["criticality"] >= .9:
                temporal = max(temporal, .75)
        else:
            temporal = 1.0
            reinforce = min(1 + .12*math.log1p(m["confirmations"]-1), 1.5)
            base *= .25 + .75*m["importance"]
    else:
        raise ValueError(policy)
    return base * temporal * reinforce

def main():
    policies = ["no_decay", "age_only", "frequency_only", "adaptive", "validity_context"]
    switch = [rec("A", age, importance=.55, reliability=.9, confirmations=100, source_quality=.9)
              for age in range(120,20,-1)]
    switch += [rec("B", age, importance=.65, reliability=.95, confirmations=21, source_quality=.95)
               for age in range(20,-1,-1)]
    rumor = [rec("FALSE", 1, importance=.2, reliability=.6, confirmations=100, source_quality=.65),
             rec("TRUE", 0, importance=.8, reliability=.98, confirmations=1, source_quality=.99)]
    critical = rec("KEEP", 180, importance=.95, criticality=1, reliability=.99,
                   confirmations=1, source_quality=1)
    stable = [rec("RULE", age, importance=.8, reliability=.98, confirmations=15,
                  source_quality=.98) for age in range(150,0,-10)]
    contextual = [rec("WINTER_RULE", 2, importance=.9, reliability=.99, confirmations=30,
                      context="winter", source_quality=.99),
                  rec("SUMMER_RULE", 2, importance=.6, reliability=.95, confirmations=2,
                      context="summer", source_quality=.95)]
    rows = []
    for p in policies:
        sw = [dict(m, validity=("expired" if m["label"]=="A" else "open"))
              for m in switch] if p == "validity_context" else switch
        votes = {lab:sum(influence(m,p) for m in sw if m["label"]==lab) for lab in ("A","B")}
        rows.append(dict(policy=p, scenario="regime_switch", winner=max(votes,key=votes.get),
                         expected="B", passed=int(votes["B"]>votes["A"]),
                         detail=f'A={votes["A"]:.3f}; B={votes["B"]:.3f}'))
        votes = {lab:sum(influence(m,p) for m in rumor if m["label"]==lab) for lab in ("FALSE","TRUE")}
        rows.append(dict(policy=p, scenario="repeated_falsehood", winner=max(votes,key=votes.get),
                         expected="TRUE", passed=int(votes["TRUE"]>votes["FALSE"]),
                         detail=f'FALSE={votes["FALSE"]:.3f}; TRUE={votes["TRUE"]:.3f}'))
        w = influence(critical,p)
        rows.append(dict(policy=p, scenario="rare_critical_fact", winner="RETAIN" if w>=.25 else "WEAK",
                         expected="RETAIN", passed=int(w>=.25), detail=f"influence={w:.3f}"))
        w = sum(influence(m,p) for m in stable)
        rows.append(dict(policy=p, scenario="stable_verified_rule", winner="RETAIN" if w>=1 else "WEAK",
                         expected="RETAIN", passed=int(w>=1), detail=f"influence={w:.3f}"))
        votes = {lab:sum(influence(m,p,"summer") for m in contextual if m["label"]==lab)
                 for lab in ("WINTER_RULE","SUMMER_RULE")}
        rows.append(dict(policy=p, scenario="context_mismatch", winner=max(votes,key=votes.get),
                         expected="SUMMER_RULE", passed=int(votes["SUMMER_RULE"]>votes["WINTER_RULE"]),
                         detail=f'WINTER={votes["WINTER_RULE"]:.3f}; SUMMER={votes["SUMMER_RULE"]:.3f}'))
    assert len(rows) == 25
    summary = {p: {"passed":sum(r["passed"] for r in rows if r["policy"]==p), "total":5}
               for p in policies}
    assert summary == {"no_decay":{"passed":4,"total":5}, "age_only":{"passed":4,"total":5},
                       "frequency_only":{"passed":3,"total":5}, "adaptive":{"passed":5,"total":5},
                       "validity_context":{"passed":5,"total":5}}
    out=Path(__file__).resolve().parent
    with (out/"memory_regulator_benchmark_2026-12-13.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    (out/"memory_regulator_benchmark_2026-12-13-summary.json").write_text(
        json.dumps({"benchmark":"toy deterministic memory influence benchmark",
                    "warning":"Not a model of human memory or LLM hallucination.",
                    "scenario_pass_counts":summary,"rows":rows},ensure_ascii=False,indent=2),
        encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    print("ASSERTIONS: PASS; rows:",len(rows))

if __name__ == "__main__":
    main()
