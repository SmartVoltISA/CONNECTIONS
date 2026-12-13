#!/usr/bin/env python3
"""Ω dynamic-boundary feedback toy model; not GR or GRMHD."""
import numpy as np
import pandas as pd
from pathlib import Path
OUT=Path(__file__).resolve().parent

def simulate(case,a0,coupling,mdot=.02,T=200,dt=.02,spinup_after_100=False):
    n=int(T/dt); M=1.; a=float(a0); R=1.; P=.55; plasma=.5; center=0.; rows=[]
    for i in range(n):
        t=i*dt
        Lacc=(.057+.12*a)*mdot
        Lspin=min(coupling*.012*a*a*P,max(0,.29*M*a*a)/dt)
        outflow=.65*Lspin+.15*Lacc
        plasma=max(0.,plasma+(.8*mdot+3*outflow-.7*plasma)*dt)
        target_R=np.clip(.62+.9*plasma+.8*(outflow-mdot*.5),.35,1.8)
        R+=.08*(target_R-R)*dt
        target_P=np.clip(.25+.35*plasma+.55*coupling*a*a,.08,.95)
        P+=.12*(target_P-P)*dt
        torque=.035*mdot*(1-a)
        if spinup_after_100 and t>=100: torque+=.003*(.9-a)
        a=float(np.clip(a+(torque-.55*Lspin/max(M,.1))*dt,0,.998))
        M+=(mdot-Lacc-Lspin)*dt
        target_center=.12*(outflow-mdot*.5)+.08*(P-.5)
        center+=.06*(target_center-center)*dt
        if i%50==0:
            rows.append((t,M,a,Lacc,Lspin,outflow,plasma,R,P,center))
    return pd.DataFrame(rows,columns=["time","mass_proxy","spin","P_accretion","P_spin","outflow","plasma","boundary_R","permeability_P","center"])

def main():
    cases=[
      ("low_spin_weak_field",.10,.25,False),
      ("high_spin_weak_field",.90,.25,False),
      ("low_spin_strong_field",.10,1.,False),
      ("high_spin_strong_field",.90,1.,False),
      ("high_spin_very_strong_field",.90,2.,False),
      ("high_spin_strong_with_spinup_after_t100",.90,1.,True),
      ("high_spin_strong_no_spinup_control",.90,1.,False)]
    allruns=[]; summary=[]
    for name,a0,coupling,spinup in cases:
        d=simulate(name,a0,coupling,spinup_after_100=spinup); d["case"]=name; allruns.append(d)
        summary.append({"case":name,"initial_spin":a0,"coupling":coupling,"mass_inflow":.02,
          "mean_accretion_power":d.P_accretion.mean(),"mean_spin_extraction":d.P_spin.mean(),
          "mean_total_output":(d.P_accretion+d.P_spin).mean(),
          "spin_output_fraction":d.P_spin.sum()/(d.P_accretion.sum()+d.P_spin.sum()),
          "final_spin":d.spin.iloc[-1],"final_boundary_R":d.boundary_R.iloc[-1],
          "final_permeability":d.permeability_P.iloc[-1],"final_plasma":d.plasma.iloc[-1],
          "boundary_min":d.boundary_R.min(),"boundary_max":d.boundary_R.max(),
          "center_shift":d.center.iloc[-1]-d.center.iloc[0]})
    pd.concat(allruns,ignore_index=True).to_csv(OUT/"omega_boundary_feedback_timeseries_2026-12-13.csv",index=False)
    pd.DataFrame(summary).to_csv(OUT/"omega_boundary_feedback_summary_2026-12-13.csv",index=False)
    print(pd.DataFrame(summary).to_string(index=False))
if __name__=="__main__": main()
