import numpy as np
from pyscf import gto, scf, mcscf, ao2mo
from pyblock2.driver.core import DMRGDriver, SymmetryTypes

class Block2CASSolver:
    """Minimal in-process DMRG active-space solver for pyscf CASSCF (no point group, SU2 mode)."""
    def __init__(self, bond_dim=500, n_threads=4, scratch="./tmp_scf"):
        self.M, self.nt, self.scratch = bond_dim, n_threads, scratch
        self.driver = None; self.ket = None
        self.nroots = 1; self.spin = 0
    def kernel(self, h1, h2, norb, nelec, ci0=None, ecore=0, **kw):
        na, nb = nelec if isinstance(nelec, (tuple, list)) else ((nelec + 1) // 2, nelec // 2)
        g2e = ao2mo.restore(1, h2, norb)
        d = DMRGDriver(scratch=self.scratch, symm_type=SymmetryTypes.SU2, n_threads=self.nt)
        d.initialize_system(n_sites=norb, n_elec=na + nb, spin=na - nb)
        mpo = d.get_qc_mpo(h1e=h1, g2e=g2e, ecore=ecore, iprint=0)
        ket = d.get_random_mps(tag="CAS", bond_dim=self.M // 2, nroots=1)
        e = d.dmrg(mpo, ket, n_sweeps=16, bond_dims=[self.M // 2] * 4 + [self.M] * 4,
                   noises=[1e-4] * 4 + [1e-5] * 4 + [0], thrds=[1e-10] * 8, iprint=0)
        self.driver, self.ket = d, ket
        return e, ket
    def make_rdm1(self, ket, norb, nelec):
        return self.driver.get_1pdm(ket)
    def make_rdm12(self, ket, norb, nelec):
        dm1 = self.driver.get_1pdm(ket)
        dm2 = self.driver.get_2pdm(ket).transpose(0, 3, 1, 2)   # -> pyscf (chemist) ordering
        return dm1, dm2

mol = gto.M(atom="N 0 0 0; N 0 0 1.4", basis="cc-pvdz", verbose=0)
mf = scf.RHF(mol).run()
ref = mcscf.CASSCF(mf, 8, 10); eref = ref.kernel()[0]
mc = mcscf.CASSCF(mf, 8, 10); mc.fcisolver = Block2CASSolver(bond_dim=400)
mc.fcisolver.spin = 0
e = mc.kernel()[0]
print(f"CASSCF(10e,8o) pyscf-FCI solver : {eref:.10f}")
print(f"CASSCF(10e,8o) block2 DMRG solver: {e:.10f}   diff={e-eref:.2e}")
