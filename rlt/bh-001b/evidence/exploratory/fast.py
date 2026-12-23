import ctypes, sys, numpy as np, time
sys.path.insert(0,'../../../bh-001a/scripts')
from bhlib import *
lib=ctypes.CDLL('./sv.so')
def ev(L,G,n,marks):
    L=np.ascontiguousarray(L,complex);B,D=L.shape[:2];st=np.zeros((B,1<<n),complex);st[:,0]=1;G=np.ascontiguousarray(G,complex);out={};p=0
    f=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    for m in marks:
        lib.evolve(n,B,D,p,m,f(L),f(G),f(st));p=m;out[m]=entropy(st,n//2,n)
    out['st']=st;return out
def biased(sd,D,n,mu):
    U=np.empty((len(sd),D,n,2,2),complex)
    for b,s in enumerate(sd):
        q=rng_of(s,b'iso').standard_normal((D,n,4));q[...,0]+=mu;q/=np.linalg.norm(q,axis=-1,keepdims=True);w,x,y,z=np.moveaxis(q,-1,0)
        U[b,...,0,0],U[b,...,0,1],U[b,...,1,0],U[b,...,1,1]=w-1j*z,-y-1j*x,y-1j*x,w+1j*z
    return U
sig=np.array([X,Y,Z])
def gpq(p,q,t=math.pi/4): return math.cos(t)*np.eye(4)+1j*math.sin(t)*np.kron(np.tensordot(p,sig,1),np.tensordot(q,sig,1))
def rotm(u): return np.array([[np.trace(sig[a]@u@sig[b]@u.conj().T).real/2 for b in range(3)] for a in range(3)])
def kappa(p,q,u,v):  # gate (u x v) exp(i t p.s x q.s); overlap of successive axes on a shared qubit
    return ((rotm(v)@q@p)**2+(rotm(u)@p@q)**2)/2
