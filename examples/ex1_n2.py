import time, numpy as np
from pyscf import gto, scf, fci
from pyblock2._pyscf.ao2mo import integrals as itg
from pyblock2.driver.core import DMRGDriver, SymmetryTypes

for r in [1.1, 2.2]:
    mol = gto.M(atom=f"N 0 0 0; N 0 0 {r}", basis="sto3g", symmetry="d2h", verbose=0)
    mf = scf.RHF(mol).run(conv_tol=1e-14)
    ncas, n_elec, spin, ecore, h1e, g2e, orb_sym = itg.get_rhf_integrals(mf, ncore=0, ncas=None, g2e_symm=8)
    t0 = time.time()
    driver = DMRGDriver(scratch="./tmp", symm_type=SymmetryTypes.SU2, n_threads=4)
    driver.initialize_system(n_sites=ncas, n_elec=n_elec, spin=spin, orb_sym=orb_sym)
    mpo = driver.get_qc_mpo(h1e=h1e, g2e=g2e, ecore=ecore, iprint=0)
    ket = driver.get_random_mps(tag="GS", bond_dim=250, nroots=1)
    e = driver.dmrg(mpo, ket, n_sweeps=20, bond_dims=[250]*4+[500]*4,
                    noises=[1e-4]*4+[1e-5]*4+[0], thrds=[1e-10]*8, iprint=0)
    t1 = time.time()
    efci = fci.FCI(mf).kernel()[0]
    pdm1 = driver.get_1pdm(ket)
    nocc = np.linalg.eigvalsh(pdm1)[::-1]
    ents = None
    print(f"R={r}  E_HF={mf.e_tot:.10f}  E_DMRG={e:.10f}  E_FCI={efci:.10f}  diff={e-efci:.2e}  t_dmrg={t1-t0:.1f}s")
    print("  natural occ:", np.round(nocc, 4))


# orbital entropies in SZ mode (SU2 mode raised TypeError in block2 0.5.4)
mol = gto.M(atom="N 0 0 0; N 0 0 2.2", basis="sto3g", symmetry="d2h", verbose=0)
mf = scf.RHF(mol).run(conv_tol=1e-14)
ncas, n_elec, spin, ecore, h1e, g2e, orb_sym = itg.get_rhf_integrals(mf, ncore=0, ncas=None, g2e_symm=8)
driver = DMRGDriver(scratch="./tmp", symm_type=SymmetryTypes.SZ, n_threads=4)
driver.initialize_system(n_sites=ncas, n_elec=n_elec, spin=spin, orb_sym=orb_sym)
mpo = driver.get_qc_mpo(h1e=h1e, g2e=g2e, ecore=ecore, iprint=0)
ket = driver.get_random_mps(tag="GS2", bond_dim=250, nroots=1)
e = driver.dmrg(mpo, ket, n_sweeps=20, bond_dims=[250]*4+[500]*4, noises=[1e-4]*4+[1e-5]*4+[0], thrds=[1e-10]*8, iprint=0)
ents = driver.get_orbital_entropies(ket, orb_type=1)
print("SZ R=2.2 E=%.10f" % e, "1-orb entropies:", np.round(ents, 3))
