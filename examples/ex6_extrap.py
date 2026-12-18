import numpy as np, json
from pyscf import gto, scf
from pyblock2._pyscf.ao2mo import integrals as itg
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
EFCI = -108.9751246263397
mol = gto.M(atom="N 0 0 0; N 0 0 1.6", basis="cc-pvdz", symmetry="d2h", verbose=0)
mf = scf.RHF(mol).run(conv_tol=1e-12)
ncas, n_elec, spin, ecore, h1e, g2e, orb_sym = itg.get_rhf_integrals(mf, ncore=2, ncas=16, g2e_symm=8)
driver = DMRGDriver(scratch="./tmp_x", symm_type=SymmetryTypes.SU2, n_threads=4)
driver.initialize_system(n_sites=ncas, n_elec=n_elec, spin=spin, orb_sym=orb_sym)
mpo = driver.get_qc_mpo(h1e=h1e, g2e=g2e, ecore=ecore, iprint=0)
ket = driver.get_random_mps(tag="X", bond_dim=200, nroots=1)
driver.dmrg(mpo, ket, n_sweeps=12, bond_dims=[200]*4+[400]*8, noises=[1e-4]*4+[1e-5]*4+[0], thrds=[1e-10]*12, iprint=0)
out=[]
for M in [300, 250, 200, 150, 100]:
    e = driver.dmrg(mpo, ket, n_sweeps=4, bond_dims=[M]*4, noises=[0]*4, thrds=[1e-10]*4, iprint=0)
    bd, dws, es = driver.get_dmrg_results()
    out.append((M, float(dws[-1]), float(e)))
    print(f"M={M} dw={dws[-1]:.3e} E={e:.10f} err={e-EFCI:.2e}")
dw = np.array([o[1] for o in out]); E = np.array([o[2] for o in out])
p = np.polyfit(dw, E, 1)
print(f"linear extrapolation E(dw->0) = {p[1]:.10f}  err vs FCI = {p[1]-EFCI:.2e}")
json.dump({"rows":out,"fit":list(p),"efci":EFCI}, open("ex6.json","w"))
