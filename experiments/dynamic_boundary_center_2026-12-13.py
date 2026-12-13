#!/usr/bin/env python3
"""Toy model: emergent weighted center and adaptive boundary; not physical evidence."""
import numpy as np
import pandas as pd
from pathlib import Path

OUT=Path(__file__).resolve().parent

def simulate(seed, mode, steps=360):
    rng=np.random.default_rng(seed)
    x=np.array([-.35,.35])+rng.normal(0,.01,2)
    mass=np.array([1.,1.])
    R=.8; P=.55; rows=[]
    for t in range(steps):
        if t<120: inflow,loss,bias=.075,.025,.35
        elif t<240: inflow,loss,bias=.05,.05,0.
        else: inflow,loss,bias=.025,.075,-.35
        shares=np.array([.5-bias,.5+bias])
        mass += inflow*shares-loss*mass
        center=float(np.dot(mass,x)/mass.sum())
        rel=x-center
        drive=(inflow-loss)*P
        pressure=np.maximum(np.abs(rel)-R,0)
        x += np.array([-1.,1.])*drive-.055*P*rel-.28*pressure*np.sign(rel)-loss*.12*rel+rng.normal(0,.0015,2)
        spread=float(np.sqrt(np.dot(mass,(x-center)**2)/mass.sum()))
        if mode=="fixed":
            R,P=.8,.55
        else:
            target_R=np.clip(.55+2.0*(inflow-loss)+.65*spread,.3,1.4)
            R+=.04*(target_R-R)
            if mode=="dynamic_RP":
                pressure_level=max(spread-R,0)
                target_P=np.clip(.68-.45*pressure_level+.18*(inflow-loss),.15,.85)
                P+=.05*(target_P-P)
            else: P=.55
        center=float(np.dot(mass,x)/mass.sum())
        rows.append((t,x[0],x[1],center,R,P,abs(x[1]-x[0]),spread,mass[0],mass[1]))
    return pd.DataFrame(rows,columns=["t","x_plus","x_minus","center","R","P","separation","spread","mass_plus","mass_minus"])

def main():
    records=[]
    for mode in ("fixed","dynamic_R","dynamic_RP"):
        for seed in range(300):
            d=simulate(2026121300+seed,mode)
            avg=lambda col,a,b:float(d.loc[(d.t>=a)&(d.t<b),col].mean())
            c1,c2,c3=(avg("center",80,120),avg("center",200,240),avg("center",320,360))
            records.append({"mode":mode,"seed":seed,
                "bounded":bool(np.isfinite(d[["x_plus","x_minus","center","R","P"]].values).all() and d.separation.max()<3),
                "sep_inflow":avg("separation",80,120),"sep_balanced":avg("separation",200,240),"sep_loss":avg("separation",320,360),
                "center_inflow":c1,"center_balanced":c2,"center_loss":c3,
                "center_shift_1":abs(c2-c1),"center_shift_2":abs(c3-c2),
                "R_final":float(d.R.iloc[-1]),"P_final":float(d.P.iloc[-1]),
                "R_std":float(d.R.std()),"P_std":float(d.P.std())})
    df=pd.DataFrame(records)
    df.to_csv(OUT/"dynamic_boundary_center_runs_2026-12-13.csv",index=False)
    cols=[c for c in df.columns if c not in ("mode","seed","bounded")]
    agg=df.groupby("mode")[cols].mean()
    agg["bounded_rate"]=df.groupby("mode").bounded.mean()
    agg.reset_index().to_csv(OUT/"dynamic_boundary_center_aggregate_2026-12-13.csv",index=False)
    print(agg.round(5).to_string())
if __name__=="__main__": main()
