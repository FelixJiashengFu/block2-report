import time, numpy as np
from pyscf import gto, scf, mcscf, fci
from pyblock2._pyscf.ao2mo import integrals as itg
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
mol = gto.M(atom="N 0 0 0; N 0 0 1.6", basis="cc-pvdz", symmetry="d2h", verbose=0)
mf = scf.RHF(mol).run(conv_tol=1e-12)
mc = mcscf.CASCI(mf, 16, 10); mc.fcisolver.conv_tol=1e-10
efci = mc.kernel()[0]
print("FCI", efci, "S^2", mc.fcisolver.spin_square(mc.ci, 16, 10)[0])
ncas, n_elec, spin, ecore, h1e, g2e, orb_sym = itg.get_rhf_integrals(mf, ncore=2, ncas=16, g2e_symm=1)
driver = DMRGDriver(scratch="./tmp_cv2", symm_type=SymmetryTypes.SU2, n_threads=4)
driver.initialize_system(n_sites=ncas, n_elec=n_elec, spin=spin, orb_sym=orb_sym)
idx = driver.orbital_reordering(h1e, g2e)
print("fiedler order", idx)
h1e = h1e[idx][:, idx]; g2e = g2e[idx][:, idx][:, :, idx][:, :, :, idx]; orb_sym = np.array(orb_sym)[idx]
driver.initialize_system(n_sites=ncas, n_elec=n_elec, spin=spin, orb_sym=orb_sym)
mpo = driver.get_qc_mpo(h1e=h1e, g2e=g2e, ecore=ecore, iprint=0)
ket = driver.get_random_mps(tag="CV", bond_dim=250, nroots=1)
t0=time.time()
e0 = driver.dmrg(mpo, ket, n_sweeps=24, bond_dims=[250]*4+[500]*4+[1000]*8, noises=[1e-4]*4+[1e-5]*8+[0], thrds=[1e-10]*24, iprint=0)
print(f"DMRG (fiedler) M=1000: {e0:.10f} ({time.time()-t0:.1f}s) err={e0-efci:.2e}")
for M in [800, 600, 400, 300, 200, 100]:
    t0=time.time()
    e = driver.dmrg(mpo, ket, n_sweeps=4, bond_dims=[M]*4, noises=[0]*4, thrds=[1e-10]*4, iprint=0)
    dws = driver.get_dmrg_results()  if False else None
    print(f"M={M:4d}  E={e:.10f}  err={e-efci:.2e} t={time.time()-t0:.1f}s")
