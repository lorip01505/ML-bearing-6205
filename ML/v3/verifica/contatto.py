"""D105. Contatto normale elastico in mm, N, MPa. Confronto quasi statico separato."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.fft import rfft2,irfft2
from scipy.optimize import minimize
from scipy.optimize import brentq
from scipy.special import ellipk,ellipe
from scipy.io import loadmat

ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'dati/verifica_v32/contatto'
D.mkdir(exist_ok=True)
P=loadmat(D.parent/'passaggio/passo1_L6.mat',simplify_cells=True,variable_names=['P'])['P']
Q0=P['Q_max']
E=208000.; NU=.3; ES=E/(2*(1-NU**2))
DW=P['d_b']*1000; DP=P['D_p']*1000
RX=1/(2/DW-2/(DP+DW)); RY=1/(2/DW-1/(.53*DW))
IX=1/(2/DW+2/(DP-DW)); IY=1/(2/DW-1/(.52*DW))
# Verifica esatta per paraboloidi con integrali di Hertz.
# k rapporto semiasse trasversale/longitudinale.
def hertz(rx,ry,Q):
    def ints(k):
        m=1-k**-2
        f=ellipk(m); e=ellipe(m)
        return 2*f/k,2*(k*k*e-f)/(k**3*m),2*(f-e)/(k**3*m)
    k=brentq(lambda z:ints(z)[1]/ints(z)[2]-ry/rx,1.00001,100.)
    i0,ix,iy=ints(k)
    b=(3*Q*rx*ix/(2*np.pi*ES))**(1/3)
    a=k*b
    delta=3*Q*i0/(4*np.pi*ES*b)
    return delta,b,a,3*Q/(2*np.pi*a*b)
DI,BI,AI,PI=hertz(IX,IY,Q0)
DO,BO,AO,PO=hertz(RX,RY,Q0)
CI=DI/Q0**(2/3)
DEL=DI+DO
def prim(x,y):
    return x*np.arcsinh(y/np.abs(x))+y*np.arcsinh(x/np.abs(y))


class Contatto:
    def __init__(self,dx=.04,dy=.08,nx=60,ny=80,rx=RX,ry=RY,ci=CI):
        self.ci=ci
        self.area=dx*dy
        self.x=(np.arange(nx)-(nx-1)/2)*dx
        self.y=(np.arange(ny)-(ny-1)/2)*dy
        self.forma=nx,ny
        self.curva=self.x[:,None]**2/(2*rx)+self.y[None,:]**2/(2*ry)
        X=(np.fft.fftfreq(2*nx)*2*nx*dx)[:,None]
        Y=(np.fft.fftfreq(2*ny)*2*ny*dy)[None,:]
        H=sum(i*j*prim(X+i*dx/2,Y+j*dy/2) for i in [-1,1] for j in [-1,1])
        self.fft=rfft2(H/(np.pi*ES*self.area))
    def elastic(self,f):
        nx,ny=self.forma
        return irfft2(self.fft*rfft2(f,s=(2*nx,2*ny)))[:nx,:ny]
    def risolvi(self,profilo,delta=DEL,init=None):
        gap=self.curva+np.broadcast_to(profilo,self.forma)-delta
        att=gap<0
        f=np.zeros(self.forma)
        if not att.any():
            return f,0.,0
        def costo(z):
            f[att]=z
            U=self.elastic(f)[att]
            Q=z.sum()
            si=self.ci*Q**(2/3)
            return z@(.5*U+gap[att])+.6*Q*si,U+gap[att]+si
        z=np.zeros(att.sum()) if init is None else init[att]
        sol=minimize(costo,z,method='L-BFGS-B',jac=True,bounds=[(0,None)]*len(z),
                     options={'ftol':1e-14,'gtol':1e-9,'maxiter':800,'maxls':60})
        if not sol.success and init is not None:
            return self.risolvi(profilo,delta)
        f[att]=sol.x
        w=gap+self.elastic(f)+self.ci*f.sum()**(2/3)
        resid=np.max(abs(np.where(f>1e-8,w,np.minimum(w,0))))
        if not sol.success or resid>1e-6 or np.any(f[[0,-1]]) or np.any(f[:,[0,-1]]):
            raise ValueError((sol.message,resid,f.sum()))
        return f,resid,sol.nit
