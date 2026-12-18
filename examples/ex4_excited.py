import numpy as np
from pyscf import gto, scf, fci
from pyblock2._pyscf.ao2mo import integrals as itg
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
mol = gto.M(atom="N 0 0 0; N 0 0 1.1", basis="sto3g", symmetry="d2h", verbose=0)
mf = scf.RHF(mol).run(conv_tol=1e-14)
ncas, n_elec, spin, ecore, h1e, g2e, orb_sym = itg.get_rhf_integrals(mf, ncore=0, ncas=None, g2e_symm=8)
driver = DMRGDriver(scratch="./tmp_ex", symm_type=SymmetryTypes.SU2, n_threads=4)
driver.initialize_system(n_sites=ncas, n_elec=n_elec, spin=0, orb_sym=orb_sym)
mpo = driver.get_qc_mpo(h1e=h1e, g2e=g2e, ecore=ecore, iprint=0)
ket = driver.get_random_mps(tag="EX", bond_dim=250, nroots=3)
es = driver.dmrg(mpo, ket, n_sweeps=20, bond_dims=[250]*4+[500]*4, noises=[1e-4]*4+[1e-5]*4+[0], thrds=[1e-10]*8, iprint=0)
# reference: FCI singlets in Ag irrep
cis = fci.addons.fix_spin_(fci.FCI(mf), ss=0)
cis.nroots = 3; cis.wfnsym = 'Ag'
ef = cis.kernel()[0]
print("state-averaged DMRG (singlet, Ag):", np.round(es, 10))
print("FCI (singlet, Ag):              ", np.round(ef, 10))
