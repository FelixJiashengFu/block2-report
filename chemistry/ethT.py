import numpy as np
from pyscf import gto, scf, mcscf, ao2mo
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
exec(open("eth2.py").read().split("out=[]")[0])
mol = gto.M(atom=geom(0), basis="cc-pvdz", verbose=0)
mf = scf.RHF(mol).run(conv_tol=1e-10)
mc = mcscf.CASSCF(mf, 2, 2); mc.kernel()
cas = mcscf.CASCI(mf, 12, 12)
h1e, ecore = cas.get_h1eff(mc.mo_coeff); g2e = ao2mo.restore(1, cas.get_h2eff(mc.mo_coeff), 12)
for trial,(noise,seed) in enumerate([([1e-3]*4+[1e-4]*4+[1e-5]*4+[0],1),([1e-4]*4+[1e-5]*4+[0],7),([1e-4]*4+[1e-5]*4+[0],11)]):
    d = DMRGDriver(scratch="./tmp_ethT", symm_type=SymmetryTypes.SU2, n_threads=4)
    d.initialize_system(n_sites=12, n_elec=12, spin=2)
    mpo = d.get_qc_mpo(h1e=h1e, g2e=g2e, ecore=ecore, iprint=0)
    np.random.seed(seed); d.bw.b.Random.rand_seed(seed)
    ket = d.get_random_mps(tag="T%d"%trial, bond_dim=200, nroots=1)
    e = d.dmrg(mpo, ket, n_sweeps=20, bond_dims=[200]*4+[400]*8, noises=noise, thrds=[1e-9]*12, iprint=0)
    print(trial, noise[0], seed, e, flush=True)
