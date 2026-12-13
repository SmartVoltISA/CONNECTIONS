#!/usr/bin/env python3
"""Counter-rotating helical wave-field toy model; not fluid/galaxy dynamics."""
import numpy as np
r=np.linspace(0,2.2,100); phi=np.linspace(0,2*np.pi,160,endpoint=False); z=np.linspace(-1.8,1.8,110)
R,PHI,Z=np.meshgrid(r,phi,z,indexing="ij")
Ai=np.exp(-0.5*((R-.72)/.34)**2); Ao=np.exp(-0.5*((R-1.42)/.38)**2)
k,m,omega=2.8,2,1.0
def field(t,direction="counter"):
    sign=1 if direction=="counter" else -1
    return Ai*np.cos(k*Z+m*PHI-omega*t)+Ao*np.cos(k*Z+sign*m*PHI-omega*t)
for mode in ("counter","same"):
    E=np.mean([field(t,mode)**2 for t in (0,np.pi/2,np.pi,3*np.pi/2)],axis=0)
    core=R<.35; ann=(R>.75)&(R<1.35)
    print(mode, "core_fraction",E[core].sum()/E.sum(),
          "annulus_fraction",E[ann].sum()/E.sum(),
          "peak_radius",r[np.argmax(E.mean(axis=(1,2)))])
