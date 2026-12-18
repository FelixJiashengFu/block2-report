import time, numpy as np
from pyscf import gto, scf, mcscf
from pyblock2._pyscf.ao2mo import integrals as itg
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
mol = gto.M(atom="N 0 0 0; N 0 0 1.6", basis="cc-pvdz", symmetry="d2h", verbose=0)
mf = scf.RHF(mol).run(conv_tol=1e-12)
ncore, ncas, nel = 2, 16, 10
ncas_, n_elec, spin, ecore, h1e, g2e, orb_sym = itg.get_rhf_integrals(mf, ncore=ncore, ncas=ncas, g2e_symm=8)
t0=time.time()
mc = mcscf.CASCI(mf, ncas, nel); mc.fcisolver.conv_tol=1e-10
efci = mc.kernel()[0]; tfci=time.time()-t0
print(f"CASCI(10e,16o) FCI = {efci:.10f}  ({tfci:.1f}s)")
driver = DMRGDriver(scratch="./tmp_cv", symm_type=SymmetryTypes.SU2, n_threads=4)
driver.initialize_system(n_sites=ncas, n_elec=n_elec, spin=spin, orb_sym=orb_sym)
mpo = driver.get_qc_mpo(h1e=h1e, g2e=g2e, ecore=ecore, iprint=0)
ket = driver.get_random_mps(tag="CV", bond_dim=400, nroots=1)
t0=time.time()
e0 = driver.dmrg(mpo, ket, n_sweeps=16, bond_dims=[400]*6+[800]*6, noises=[1e-4]*4+[1e-5]*4+[0], thrds=[1e-10]*12, iprint=0)
print(f"DMRG M=800 converged: {e0:.10f}  ({time.time()-t0:.1f}s)  err={e0-efci:.2e}")
# reverse schedule for extrapolation
rows=[]
for M in [400, 300, 200, 100, 50]:
    t0=time.time()
    e = driver.dmrg(mpo, ket, n_sweeps=4, bond_dims=[M]*4, noises=[0]*4, thrds=[1e-10]*4, iprint=0)
    dws = driver.get_dmrg_results()[1] if False else None
    _, dw, _ = (None, None, None)
    sw = driver._sweep_discarded_weights if hasattr(driver,'_sweep_discarded_weights') else None
    rows.append((M, e, time.time()-t0))
    print(f"M={M:4d}  E={e:.10f}  err={e-efci:.2e}")
