#!/usr/bin/env python3
"""Minimal temporal-memory interference model. Python 3.10+."""
import csv, json, math
from pathlib import Path

PRE, POST = 100, 100

def simulate(policy, parameter=None):
    records=[]
    predictions=[]
    for t in range(PRE+POST):
        true_outcome=0 if t<PRE else 1
        records.append((t,true_outcome))
        votes=[0.0,0.0]
        for stored_at,outcome in records:
            age=t-stored_at
            if policy=="no_decay":
                weight=1.0
            elif policy=="exponential":
                weight=math.exp(-age/parameter)
            elif policy=="window":
                weight=1.0 if age<parameter else 0.0
            else:
                raise ValueError(policy)
            votes[outcome]+=weight
        prediction=0 if votes[0]>=votes[1] else 1
        predictions.append(prediction)

    post=predictions[PRE:]
    error_fraction=sum(p!=1 for p in post)/POST
    recovery=None
    for i in range(len(post)-9):
        if all(p==1 for p in post[i:i+10]):
            recovery=i+1
            break
    return {
        "policy":policy,
        "parameter":parameter,
        "post_change_error_fraction":error_fraction,
        "stable_correct_retrieval_step":recovery
    }

def main():
    rows=[simulate("no_decay")]
    rows += [simulate("exponential",tau) for tau in (5,10,20,40,80)]
    rows += [simulate("window",w) for w in (5,10,20,40,80)]
    with Path("memory_temporal_interference.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    Path("memory_temporal_interference_summary.json").write_text(
        json.dumps({"pre_change_steps":PRE,"post_change_steps":POST,
                    "model":"single recurring cue; outcome changes from 0 to 1",
                    "results":rows},indent=2),encoding="utf-8")
    print(json.dumps(rows,indent=2))

if __name__=="__main__":
    main()
