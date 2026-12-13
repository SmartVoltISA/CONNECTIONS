#!/usr/bin/env python3
"""Phenomenological Ω boundary hysteresis probe; not an astrophysical simulation."""
import numpy as np
import pandas as pd
from pathlib import Path
OUT=Path(__file__).resolve().parent

def run(boundary_gain=.08, permeability_gain=.12, plasma_decay=.7):
    phases=[("high_1",.90,100),("depleted",.25,100),
            ("restored",.90,100),("depleted_again",.25,100)]
    M=1.; a=.90; R=1.; P=.55; plasma=.5; rows=[]; t=0.; dt=.02
    for phase,target,duration in phases:
        for _ in range(int(duration/dt)):
            mdot=.02
            Lacc=(.057+.12*a)*mdot
            Lspin=min(.012*a*a*P,max(0.,.29*M*a*a)/dt)
            out=.65*Lspin+.15*Lacc
            plasma=max(0.,plasma+(.8*mdot+3*out-plasma_decay*plasma)*dt)
            r_target=np.clip(.62+.9*plasma+.8*(out-mdot*.5),.35,1.8)
            R+=boundary_gain*(r_target-R)*dt
            p_target=np.clip(.25+.35*plasma+.55*a*a,.08,.95)
            P+=permeability_gain*(p_target-P)*dt
            a=float(np.clip(a+(.035*(target-a)-.55*Lspin/max(M,.1))*dt,0,.998))
            M+=(mdot-Lacc-Lspin)*dt
            if int(t/dt)%25==0:
                rows.append((t,phase,a,R,P,plasma,out))
            t+=dt
    return pd.DataFrame(rows,columns=["time","phase","spin","R","P","plasma","outflow"])

def hysteresis(df):
    down=df[df.phase=="depleted"]; up=df[df.phase=="restored"]
    bins=np.linspace(.28,.85,20); vals=[]
    for lo,hi in zip(bins[:-1],bins[1:]):
        x=down[(down.spin>=lo)&(down.spin<hi)]
        y=up[(up.spin>=lo)&(up.spin<hi)]
        if len(x) and len(y):
            vals.append((x.R.mean()-y.R.mean(),x.P.mean()-y.P.mean()))
    a=np.asarray(vals)
    return {"matched_bins":len(a),
      "mean_abs_delta_R":float(np.mean(np.abs(a[:,0]))),
      "mean_abs_delta_P":float(np.mean(np.abs(a[:,1])))}

def main():
    variants={
      "baseline_lagged":run(.08,.12,.7),
      "fast_boundary_plasma":run(.8,.12,5.0),
      "fast_all_state_relaxation":run(.8,.8,5.0)}
    summaries=[]
    for name,df in variants.items():
        df["variant"]=name
        summaries.append({"variant":name,**hysteresis(df),
          "final_spin":float(df.spin.iloc[-1]),"final_R":float(df.R.iloc[-1]),
          "final_P":float(df.P.iloc[-1]),"final_plasma":float(df.plasma.iloc[-1])})
    pd.concat(variants.values(),ignore_index=True).to_csv(OUT/"omega_boundary_hysteresis_timeseries_2026-12-13.csv",index=False)
    pd.DataFrame(summaries).to_csv(OUT/"omega_boundary_hysteresis_summary_2026-12-13.csv",index=False)
    print(pd.DataFrame(summaries).to_string(index=False))
if __name__=="__main__": main()
