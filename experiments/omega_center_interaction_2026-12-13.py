#!/usr/bin/env python3
"""Ω isolated multi-center interaction test. Gray-Scott reaction-diffusion toy model."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.ndimage import label
from pathlib import Path
OUT=Path(__file__).resolve().parent
N=64; STEPS=4000; F=.05; K=.065

def lap(x):
    return np.roll(x,1,0)+np.roll(x,-1,0)+np.roll(x,1,1)+np.roll(x,-1,1)-4*x

def detect(v,contrast=.06,min_area=5):
    lab,n=label(v>(float(v.mean())+contrast)); result=[]
    for j in range(1,n+1):
        pts=np.argwhere(lab==j)
        if len(pts)>=min_area:
            vals=v[lab==j]; peak=pts[np.argmax(vals)]
            result.append((float(pts[:,0].mean()),float(pts[:,1].mean()),float(vals.max()),len(pts)))
    return sorted(result,key=lambda q:q[2],reverse=True)

def run(locs,amps=None,omega=0.,steps=STEPS,record=50):
    if amps is None: amps=[.28]*len(locs)
    u=np.ones((N,N)); v=np.zeros((N,N))
    for (x,y),amp in zip(locs,amps):
        v[x-2:x+3,y-2:y+3]=amp; u[x-2:x+3,y-2:y+3]=.88
    hist=[]; snaps={0:v.copy()}
    for t in range(1,steps+1):
        gx=(np.roll(v,-1,1)-np.roll(v,1,1))*.5
        gy=(np.roll(v,-1,0)-np.roll(v,1,0))*.5
        gm=np.sqrt(gx*gx+gy*gy)+1e-9
        layer=np.tanh((v-v.mean())/(.10*v.mean()+1e-8))
        vx=-omega*layer*gy/(1+gm); vy=omega*layer*gx/(1+gm)
        du=(np.roll(u*vx,-1,1)-np.roll(u*vx,1,1))*.5+(np.roll(u*vy,-1,0)-np.roll(u*vy,1,0))*.5
        dv=(np.roll(v*vx,-1,1)-np.roll(v*vx,1,1))*.5+(np.roll(v*vy,-1,0)-np.roll(v*vy,1,0))*.5
        uvv=u*v*v
        u=np.clip(u+.16*lap(u)-uvv+F*(1-u)-du,0,1.5)
        v=np.clip(v+.08*lap(v)+uvv-(F+K)*v-dv,0,1.5)
        if t%record==0:
            cs=detect(v)
            hist.append((t,len(cs),float(v.mean()),float(v.std()),float(v.max())))
        if t in (250,1000,2000,4000): snaps[t]=v.copy()
    return u,v,pd.DataFrame(hist,columns=["step","center_count","mean_v","sd_v","max_v"]),snaps

def main():
    scenarios=[
      ("two_centers_no_rotation",[(23,32),(41,32)],[.28,.28],0.),
      ("two_centers_medium_rotation",[(23,32),(41,32)],[.28,.28],.08),
      ("two_centers_strong_rotation",[(23,32),(41,32)],[.28,.28],.16),
      ("two_centers_high_rotation",[(23,32),(41,32)],[.28,.28],.30),
      ("three_centers_equal",[(16,32),(32,32),(48,32)],[.28,.28,.28],0.),
      ("three_centers_weak_middle",[(16,32),(32,32),(48,32)],[.28,.20,.28],0.),
      ("three_centers_strong_middle",[(16,32),(32,32),(48,32)],[.28,.35,.28],0.)]
    summaries=[]; histories=[]; fields={}
    for name,locs,amps,omega in scenarios:
        u,v,h,sn=run(locs,amps,omega)
        cs=detect(v); fields[name]=sn[4000]
        h["case"]=name; histories.append(h)
        summaries.append({"case":name,"initial_centers":len(locs),"omega":omega,
          "final_centers":len(cs),"center_coordinates":[(round(x[0],2),round(x[1],2)) for x in cs],
          "peak_values":[round(x[2],5) for x in cs],"mean_v":float(v.mean()),
          "sd_v":float(v.std()),"max_v":float(v.max()),"finite":bool(np.isfinite(v).all())})
    pd.DataFrame(summaries).to_csv(OUT/"omega_center_interaction_summary_2026-12-13.csv",index=False)
    pd.concat(histories,ignore_index=True).to_csv(OUT/"omega_center_interaction_timeseries_2026-12-13.csv",index=False)
    fig,axs=plt.subplots(2,2,figsize=(9,8))
    keys=["two_centers_no_rotation","two_centers_medium_rotation","two_centers_high_rotation","three_centers_equal"]
    for ax,key in zip(axs.flat,keys):
        ax.imshow(fields[key],origin="lower")
        ax.set_title(key.replace("_"," ")); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(OUT/"omega_center_interaction_fields_2026-12-13.png",dpi=170)
    fig,ax=plt.subplots(figsize=(9,4.5))
    for h in histories:
        key=h.case.iloc[0]
        if key in ("two_centers_no_rotation","two_centers_medium_rotation","two_centers_high_rotation","three_centers_equal"):
            ax.plot(h.step,h.center_count,label=key)
    ax.set_xlabel("step"); ax.set_ylabel("detected structures"); ax.set_title("Structure persistence / splitting")
    ax.grid(alpha=.2); ax.legend(fontsize=7); fig.tight_layout()
    fig.savefig(OUT/"omega_center_interaction_dynamics_2026-12-13.png",dpi=170)
    print(pd.DataFrame(summaries).to_string(index=False))

if __name__=="__main__": main()
