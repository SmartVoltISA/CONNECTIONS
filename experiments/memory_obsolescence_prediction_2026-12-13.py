#!/usr/bin/env python3
"""Synthetic early-warning benchmark; not a model of human memory or LLMs."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

SEEDS=1000
STEPS=220
WINDOW=32
SLOPE_THRESHOLD=-0.008
HORIZON=30
PERSISTENCE=8
NOISE=0.05
OUT=Path(__file__).resolve().parent

def observations(seed, scenario):
    rng=np.random.default_rng(seed)
    out=[]
    for t in range(STEPS):
        if scenario=="stable": p=1-NOISE
        elif scenario=="transient": p=(1-NOISE) if not (90<=t<105) else 0.25
        elif scenario=="gradual":
            if t<60: p=1-NOISE
            elif t<160: p=(1-NOISE)-((1-2*NOISE)*(t-60)/100)
            else: p=NOISE
        else: raise ValueError(scenario)
        out.append(float(rng.random()<p))
    return np.asarray(out)

def warning(obs):
    w=sliding_window_view(obs,WINDOW)
    x=np.arange(WINDOW,dtype=float); xc=x-x.mean()
    means=w.mean(axis=1)
    slopes=((w-means[:,None])@xc)/float((xc*xc).sum())
    fitted=means+slopes*((WINDOW-1)-x.mean())
    times=np.full(slopes.shape,np.inf)
    valid=slopes<0
    times[valid]=(0.5-fitted[valid])/slopes[valid]
    ok=(slopes<SLOPE_THRESHOLD)&(times>0)&(times<=HORIZON)
    streaks=np.convolve(ok.astype(int),np.ones(PERSISTENCE,dtype=int),mode="valid")
    ix=np.flatnonzero(streaks==PERSISTENCE)
    return int(ix[0]+WINDOW-1) if len(ix) else None

def reactive(obs):
    for t in range(15,len(obs)):
        if obs[t-15:t+1].mean()<0.5: return t
    return None

def main():
    rows=[]
    for j,scenario in enumerate(("stable","transient","gradual")):
        for i in range(SEEDS):
            seed=2026121300+j*100000+i
            obs=observations(seed,scenario)
            warn=warning(obs); switch=reactive(obs)
            boundary=110 if scenario=="gradual" else None
            rows.append({"scenario":scenario,"seed":seed,
                "predictive_warning_step":warn,"reactive_switch_step":switch,
                "boundary_step":boundary,
                "predictive_false_warning":bool(warn is not None and scenario!="gradual"),
                "reactive_false_switch":bool(switch is not None and scenario!="gradual"),
                "predictive_lead":boundary-warn if boundary is not None and warn is not None else None})
    df=pd.DataFrame(rows)
    df.to_csv(OUT/"memory_obsolescence_prediction_2026-12-13-runs.csv",index=False)
    agg=[]
    for scenario,g in df.groupby("scenario"):
        agg.append({"scenario":scenario,"runs":len(g),
            "predictive_warning_rate":float(g.predictive_warning_step.notna().mean()),
            "reactive_switch_rate":float(g.reactive_switch_step.notna().mean()),
            "predictive_false_warning_rate":float(g.predictive_false_warning.mean()),
            "reactive_false_switch_rate":float(g.reactive_false_switch.mean()),
            "mean_predictive_warning_step":float(g.predictive_warning_step.dropna().mean()) if g.predictive_warning_step.notna().any() else None,
            "mean_reactive_switch_step":float(g.reactive_switch_step.dropna().mean()) if g.reactive_switch_step.notna().any() else None,
            "mean_predictive_lead":float(g.predictive_lead.dropna().mean()) if g.predictive_lead.notna().any() else None})
    result={"benchmark":"memory rule obsolescence early warning","synthetic_only":True,
        "parameters":{"seeds_per_scenario":SEEDS,"steps":STEPS,"noise":NOISE,
            "window":WINDOW,"slope_threshold":SLOPE_THRESHOLD,
            "forecast_horizon":HORIZON,"persistence":PERSISTENCE},
        "scenarios":agg}
    (OUT/"memory_obsolescence_prediction_2026-12-13-summary.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
