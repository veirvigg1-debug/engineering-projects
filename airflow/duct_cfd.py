"""Fully developed laminar square duct benchmark. Cross-sectional momentum PDE;
3D velocity field reconstructed under streamwise invariance. Not manifold CFD."""
import pathlib, csv, json, numpy as np
from scipy.sparse import diags, kronsum
from scipy.sparse.linalg import spsolve
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
P=pathlib.Path(__file__).resolve().parent
a=.020; L=2.; mu=1.81e-5; rho=1.204; G=.5
odd=np.arange(1,200,2,dtype=float)
exact=G*a*a/(12*mu)*(1-192/np.pi**5*np.sum(np.tanh(odd*np.pi/2)/odd**5))
rows=[]
for n in (16,32,64,128):
    h=a/n; m=n-1
    A=diags([-np.ones(m-1),2*np.ones(m),-np.ones(m-1)],[-1,0,1],format='csr')
    M=kronsum(A,A,format='csr')/h**2
    b=np.full(m*m,G/mu)
    sol=spsolve(M,b); u=np.zeros((n+1,n+1)); u[1:-1,1:-1]=sol.reshape(m,m)
    mean=np.trapezoid(np.trapezoid(u,dx=h,axis=1),dx=h)/a**2
    re=rho*mean*a/mu; q=mean*a*a
    residual=float(np.max(np.abs(M@sol-b))/np.max(np.abs(b)))
    rows.append(dict(intervals_per_side=n,unknowns=m*m,mean_velocity_m_s=mean,flow_m3_s=q,Re=re,relative_mean_error_pct=abs(mean-exact)/exact*100,relative_linear_residual=residual))
    assert re<2300 and residual<1e-7
    if n==64: U=u.copy(); N=n
assert all(rows[i+1]['relative_mean_error_pct']<rows[i]['relative_mean_error_pct'] for i in range(len(rows)-1))
with open(P/'mesh_convergence.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
summary=dict(side_m=a,length_m=L,pressure_gradient_Pa_m=G,pressure_drop_Pa=G*L,analytic_mean_velocity_m_s=exact,finest=rows[-1],scope='Fully developed laminar square duct benchmark; not a turbulent manifold simulation.')
(P/'summary.json').write_text(json.dumps(summary,indent=2))
# A VTK structured 3D dataset: x and y axes are cross section, z is axial.
nz=21
with open(P/'duct_velocity.vtk','w') as f:
    f.write(f'# vtk DataFile Version 3.0\nFully developed square duct; SI units\nASCII\nDATASET STRUCTURED_POINTS\nDIMENSIONS {N+1} {N+1} {nz}\nORIGIN 0 0 0\nSPACING {a/N} {a/N} {L/(nz-1)}\nPOINT_DATA {(N+1)**2*nz}\nVECTORS velocity float\n')
    for k in range(nz):
        for val in U.ravel(): f.write(f'0 0 {val:.9g}\n')
    f.write('SCALARS gauge_pressure float 1\nLOOKUP_TABLE default\n')
    for k in range(nz):
        f.write((f'{G*(L-k*L/(nz-1)):.8g}\n')*((N+1)**2))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(1,2,figsize=(10.5,4.1),layout='constrained')
im=ax[0].imshow(U,extent=(0,20,0,20),origin='lower',cmap='viridis')
ax[0].set(xlabel='Cross-section x (mm)',ylabel='Cross-section y (mm)',title='Axial velocity · 64 × 64 intervals')
fig.colorbar(im,ax=ax[0],label='Velocity (m/s)',shrink=.9)
ax[1].loglog([r['intervals_per_side'] for r in rows],[r['relative_mean_error_pct'] for r in rows],'-o',color='#166d85')
ax[1].set(xlabel='Intervals per side',ylabel='Mean velocity error (%)',title='Grid convergence vs analytical series')
ax[1].grid(True,which='both',alpha=.25)
fig.suptitle('Laminar square duct | Numerical momentum-equation benchmark',fontsize=14,fontweight='bold')
fig.savefig(P/'duct_validation.png',dpi=180)
print(json.dumps(summary,indent=2))
