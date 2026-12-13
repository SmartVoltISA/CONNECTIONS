#!/usr/bin/env python3
"""Ω multi-center emergence experiment using a Gray-Scott reaction-diffusion field.
Exploratory pattern-formation model, not astrophysical GR/MHD.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.ndimage import label
from pathlib import Path

OUT=Path(__file__).resolve().parent
N=96
STEPS=8000

def laplacian(x):
    return np.roll(x,1,0)+np.roll(x,-1,0)+np.roll(x,1,1)+np.roll(x,-1,1)-4*x

def grad(x):
    return (np.roll(x,-1,1)-np.roll(x,1,1))*.5, (np.roll(x,-1,0)-np.roll(x,1,0))*.5

def divergence(fx,fy):
    return (np.roll(fx,-1,1)-np.roll(fx,1,1))*.5+(np.roll(fy,-1,0)-np.roll(fy,1,0))*.5

def detect_centers(v,threshold=.20,min_area=8,min_distance=4):
    lab,n=label(v>threshold); candidates=[]
    for j in range(1,n+1):
        pts=np.argwhere(lab==j)
        if len(pts)>=min_area:
            peak=pts[np.argmax(v[lab==j])]
            candidates.append((int(peak[0]),int(peak[1]),float(v[lab==j].max()),len(pts)))
    candidates.sort(key=lambda x:x[2],reverse=True); chosen=[]
    for item in candidates:
        if all(np.linalg.norm(np.array(item[:2])-np.array(q[:2]))>=min_distance for q in chosen):
            chosen.append(item)
    return chosen

def initialize(seed=12,seed_count=24,noise=.003):
    rng=np.random.default_rng(seed); u=np.ones((N,N)); v=noise*rng.random((N,N))
    for _ in range(seed_count):
        x=rng.integers(4,N-4); y=rng.integers(4,N-4)
        v[x-2:x+3,y-2:y+3]+=rng.uniform(.15,.35)
        u[x-2:x+3,y-2:y+3]-=rng.uniform(.05,.15)
    return np.clip(u,0,1),np.clip(v,0,1)

def simulate(F=.035,k=.065,seed=12,seed_count=24,omega=0.,steps=STEPS,dt=1.,record_every=250):
    u,v=initialize(seed,seed_count); history=[]; snapshots={0:(u.copy(),v.copy())}
    for it in range(1,steps+1):
        gx,gy=grad(v); gm=np.sqrt(gx*gx+gy*gy)+1e-9
        layer=np.tanh((v-v.mean())/(.10*v.mean()+1e-8))
        vx=-omega*layer*gy/(1+gm); vy=omega*layer*gx/(1+gm)
        adv_u=divergence(u*vx,u*vy); adv_v=divergence(v*vx,v*vy)
        uvv=u*v*v
        u=np.clip(u+dt*(.16*laplacian(u)-uvv+F*(1-u)-adv_u),0,1.5)
        v=np.clip(v+dt*(.08*laplacian(v)+uvv-(F+k)*v-adv_v),0,1.5)
        if it%record_every==0:
            history.append((it,float(v.mean()),float(v.std()),float(v.max()),len(detect_centers(v))))
        if it in (1000,3000,5000,8000): snapshots[it]=(u.copy(),v.copy())
    return u,v,pd.DataFrame(history,columns=["step","mean_v","sd_v","max_v","center_count"]),snapshots

def main():
    cases=[
      ("no_seed_control",.035,.065,12,0,0.),
      ("single_seed",.035,.065,12,1,0.),
      ("distributed_seeds",.035,.065,12,24,0.),
      ("alternate_seed_layout",.035,.065,27,24,0.),
      ("different_pattern_regime",.025,.060,12,24,0.),
      ("replicating_pattern_regime",.030,.062,12,24,0.),
      ("counter_rotation_medium",.035,.065,12,24,.08),
      ("counter_rotation_strong",.035,.065,12,24,.16)]
    summaries=[]; histories=[]; saved={}
    for name,F,k,seed,count,omega in cases:
        u,v,h,sn=simulate(F,k,seed,count,omega)
        h["case"]=name; histories.append(h); saved[name]=(u,v,sn)
        summaries.append({"case":name,"F":F,"k":k,"seed":seed,"initial_seed_count":count,"omega":omega,
          "final_center_count":len(detect_centers(v)),"mean_v":v.mean(),"sd_v":v.std(),"max_v":v.max(),
          "finite":bool(np.isfinite(v).all())})
    pd.DataFrame(summaries).to_csv(OUT/"omega_multicenter_controls_2026-12-13.csv",index=False)
    pd.concat(histories,ignore_index=True).to_csv(OUT/"omega_multicenter_rotation_dynamics_2026-12-13.csv",index=False)
    robust=[]
    for seed in (3,12,99):
        _,v,_,_=simulate(seed=seed,omega=.08)
        robust.append({"seed":seed,"final_centers":len(detect_centers(v)),"mean_v":v.mean(),"sd_v":v.std(),"max_v":v.max()})
    pd.DataFrame(robust).to_csv(OUT/"omega_multicenter_seed_robustness_2026-12-13.csv",index=False)
    fig,axs=plt.subplots(2,2,figsize=(10,9))
    for ax,(name,title) in zip(axs.flat,[("distributed_seeds","24 distributed seeds"),("single_seed","one initial seed"),("no_seed_control","no seed control"),("alternate_seed_layout","different random layout")]):
        ax.imshow(saved[name][2][8000][1],origin="lower"); ax.set_title(title); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(OUT/"omega_multicenter_final_fields_2026-12-13.png",dpi=170)
    fig,axs=plt.subplots(1,2,figsize=(11,4.5))
    for h in histories:
        if h.case.iloc[0] in ("distributed_seeds","counter_rotation_medium","counter_rotation_strong"):
            axs[0].plot(h.step,h.center_count,label=h.case.iloc[0]); axs[1].plot(h.step,h.sd_v,label=h.case.iloc[0])
    axs[0].set_title("Detected center count"); axs[0].set_xlabel("step"); axs[0].set_ylabel("centers")
    axs[1].set_title("Spatial field variation"); axs[1].set_xlabel("step"); axs[1].set_ylabel("std(v)")
    for ax in axs: ax.legend(fontsize=7); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(OUT/"omega_multicenter_dynamics_2026-12-13.png",dpi=170)
    print(pd.DataFrame(summaries).to_string(index=False))

if __name__=="__main__": main()
