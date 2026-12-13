#!/usr/bin/env python3
"""Reproducible Ω stability parameter sweep. Phenomenological toy model, not GR/MHD."""
import itertools
import numpy as np
import pandas as pd
from pathlib import Path
OUT=Path(__file__).resolve().parent

def simulate(mdot=.02,coupling=.8,a0=.72,R0=.8,P0=.5,plasma0=.35,T=300.,dt=.05):
    n=int(round(T/dt)); M=1.; a=float(a0); R=float(R0); P=float(P0); rho=float(plasma0); C=0.
    vals=[]
    for i in range(n):
        t=i*dt
        Lacc=(.057+.12*a)*mdot
        Lspin=min(coupling*.010*a*a*P,max(0.,.29*M*a*a)/dt)
        flow=.15*Lacc+.65*Lspin
        rho=max(0.,rho+(.65*mdot+2.4*flow-.55*rho)*dt)
        a=max(0.,min(.998,a+(.045*mdot*(1-a)-.45*Lspin/max(M,.2))*dt))
        Rt=max(.25,min(1.5,.50+.85*rho+.30*flow))
        Pt=max(.05,min(.95,.18+.45*rho+.40*coupling*a*a))
        R+=.035*(Rt-R)*dt; P+=.055*(Pt-P)*dt
        Ct=.10*(flow-mdot*.5)+.06*(P-.5)
        C+=.04*(Ct-C)*dt
        M+=(mdot-Lacc-Lspin)*dt
        if i%10==0: vals.append((t,M,a,R,P,rho,C,Lacc,Lspin,flow))
    return pd.DataFrame(vals,columns=["time","mass","spin","R","P","plasma","center","Lacc","Lspin","flow"])

def main():
    couplings=[0,.1,.25,.5,.8,1.2,1.8,2.5,3.5]
    mdots=[.005,.01,.02,.04,.08]; spins=[.1,.5,.9]
    initials=[("baseline",.8,.5,.35),("compressed_lowP",.45,.15,.08),("expanded_highP",1.2,.85,.8)]
    rows=[]
    for c,md,a0,(tag,R0,P0,rho0) in itertools.product(couplings,mdots,spins,initials):
        d=simulate(md,c,a0,R0,P0,rho0); tail=d[d.time>=240]; x=tail.time.to_numpy()
        trends={k:float(np.polyfit(x,tail[k].to_numpy(),1)[0]) for k in ["spin","R","P","plasma"]}
        cvs={k:float(tail[k].std()/(abs(tail[k].mean())+1e-12)) for k in ["spin","R","P","plasma"]}
        finite=bool(np.isfinite(d[["mass","spin","R","P","plasma","center"]].to_numpy()).all())
        bounded=bool(finite and d.spin.min()>=0 and d.spin.max()<=.998 and d.R.min()>=.25-1e-8 and d.R.max()<=1.5+1e-8 and d.P.min()>=.05-1e-8 and d.P.max()<=.95+1e-8 and d.plasma.min()>=0)
        conv=bool(bounded and all(abs(v)<2e-5 for v in trends.values()) and all(v<.01 for v in cvs.values()))
        rows.append({"coupling":c,"mdot":md,"initial_spin":a0,"initial_state":tag,
          "final_spin":tail.spin.mean(),"final_R":tail.R.mean(),"final_P":tail.P.mean(),
          "final_plasma":tail.plasma.mean(),"final_mass":d.mass.iloc[-1],
          "mean_spin_extraction":tail.Lspin.mean(),"mean_outflow":tail.flow.mean(),
          **{k+"_trend":v for k,v in trends.items()},**{k+"_cv":v for k,v in cvs.items()},
          "finite":finite,"bounded":bounded,"converged_by_criterion":conv})
    sw=pd.DataFrame(rows)
    sw.to_csv(OUT/"omega_stability_parameter_sweep_2026-12-13.csv",index=False)
    sw.groupby(["coupling","mdot"]).agg(mean_final_spin=("final_spin","mean"),
      sd_final_spin=("final_spin","std"),mean_final_R=("final_R","mean"),
      sd_final_R=("final_R","std"),mean_final_P=("final_P","mean"),
      sd_final_P=("final_P","std"),mean_final_plasma=("final_plasma","mean"),
      mean_spin_extraction=("mean_spin_extraction","mean"),
      converged_fraction=("converged_by_criterion","mean")).reset_index().to_csv(
      OUT/"omega_stability_aggregate_2026-12-13.csv",index=False)
    print("runs",len(sw),"finite",int(sw.finite.sum()),"bounded",int(sw.bounded.sum()),
      "converged",int(sw.converged_by_criterion.sum()))
if __name__=="__main__": main()
