#!/usr/bin/env python3
"""Autonomous Ω feedback toy model. Phenomenological, not astrophysical GR/MHD."""
import numpy as np
import pandas as pd
from pathlib import Path
OUT=Path(__file__).resolve().parent

def simulate(name, mdot=0.02, coupling=0.8, feedback=True, perturb=True, T=300.0, dt=0.02):
    n=int(T/dt); M=1.0; a=0.72; R=0.8; P=0.50; plasma=0.35; center=0.0
    rows=[]
    for i in range(n):
        t=i*dt
        disturbance=0.12 if (perturb and 100.0 <= t < 115.0) else 0.0
        eta_acc=0.057+0.12*a
        Lacc=eta_acc*mdot
        Lspin=min(coupling*0.010*a*a*P,max(0.0,0.29*M*a*a)/dt)
        outflow=0.15*Lacc+0.65*Lspin
        plasma=max(0.0,plasma+(0.65*mdot+2.4*outflow+disturbance-0.55*plasma)*dt)
        spinup=0.045*mdot*(1.0-a)
        spindown=0.45*Lspin/max(M,0.2)
        a=float(np.clip(a+(spinup-spindown)*dt,0.0,0.998))
        if feedback:
            R_target=np.clip(0.50+0.85*plasma+0.30*outflow,0.25,1.5)
            P_target=np.clip(0.18+0.45*plasma+0.40*coupling*a*a,0.05,0.95)
            R+=0.035*(R_target-R)*dt
            P+=0.055*(P_target-P)*dt
        C_target=0.10*(outflow-mdot*0.5)+0.06*(P-0.5)
        center+=0.04*(C_target-center)*dt
        M+=(mdot-Lacc-Lspin)*dt
        if i%25==0:
            rows.append((t,M,a,Lacc,Lspin,outflow,plasma,R,P,center,disturbance))
    return pd.DataFrame(rows,columns=["time","mass_proxy","spin","P_accretion","P_spin","outflow","plasma","R","P","center","disturbance"])

def main():
    specs=[("low_coupling_full_feedback",0.15,True,True),("medium_coupling_full_feedback",0.80,True,True),("high_coupling_full_feedback",1.80,True,True),("medium_coupling_fixed_boundary",0.80,False,True),("medium_coupling_no_disturbance",0.80,True,False),("zero_spin_extraction_control",0.0,True,True)]
    allruns=[]; summaries=[]
    for name,coupling,feedback,perturb in specs:
        d=simulate(name,coupling=coupling,feedback=feedback,perturb=perturb)
        d["case"]=name; allruns.append(d)
        pre=d[(d.time>=70)&(d.time<95)]; post=d[(d.time>=250)&(d.time<295)]
        summaries.append({"case":name,"coupling":coupling,"dynamic_feedback":feedback,"disturbance":perturb,"spin_pre_disturbance":pre.spin.mean(),"spin_final":post.spin.mean(),"spin_change":post.spin.mean()-pre.spin.mean(),"R_pre":pre.R.mean(),"R_final":post.R.mean(),"P_pre":pre.P.mean(),"P_final":post.P.mean(),"plasma_pre":pre.plasma.mean(),"plasma_final":post.plasma.mean(),"mean_spin_output":d.P_spin.mean(),"mean_total_outflow":d.outflow.mean(),"finite_and_bounded":bool(np.isfinite(d.select_dtypes("number").to_numpy()).all() and d.R.max()<2 and d.P.min()>=0 and d.P.max()<=1)})
    pd.DataFrame(summaries).to_csv(OUT/"omega_autonomous_feedback_summary_2026-12-13.csv",index=False)
    pd.concat(allruns,ignore_index=True).to_csv(OUT/"omega_autonomous_feedback_timeseries_2026-12-13.csv",index=False)
    print(pd.DataFrame(summaries).to_string(index=False))
if __name__=="__main__": main()
