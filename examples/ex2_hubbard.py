import time, numpy as np
from pyscf import fci
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
L, N, t, U = 8, 8, 1.0, 2.0
res = {}
for mode in ["SZ", "SU2"]:
    t0 = time.time()
    driver = DMRGDriver(scratch="./tmp_h"+mode, symm_type=getattr(SymmetryTypes, mode), n_threads=4)
    driver.initialize_system(n_sites=L, n_elec=N, spin=0)
    b = driver.expr_builder()
    pairs = np.array([[[i, i + 1], [i + 1, i]] for i in range(L - 1)]).flatten()
    onsite = np.array([[i] * 4 for i in range(L)]).flatten()
    if mode == "SZ":
        b.add_term("cd", pairs, -t); b.add_term("CD", pairs, -t)
        b.add_term("cdCD", onsite, U)
    else:
        b.add_term("(C+D)0", pairs, np.sqrt(2) * -t)
        b.add_term("((C+(C+D)0)1+D)0", onsite, U)
    mpo = driver.get_mpo(b.finalize(), iprint=0)
    ket = driver.get_random_mps(tag="KET", bond_dim=250, nroots=1)
    e = driver.dmrg(mpo, ket, n_sweeps=20, bond_dims=[250]*4+[500]*4, noises=[1e-4]*4+[1e-5]*4+[0], thrds=[1e-10]*8, cutoff=0, iprint=0)
    res[mode] = (e, time.time() - t0)
# exact diagonalization via pyscf FCI on the same lattice Hamiltonian
h1 = np.zeros((L, L))
for i in range(L - 1): h1[i, i+1] = h1[i+1, i] = -t
eri = np.zeros((L,)*4)
for i in range(L): eri[i,i,i,i] = U
eex = fci.direct_spin1.kernel(h1, eri, L, (N//2, N//2), tol=1e-12)[0]
for k,(e,dt) in res.items(): print(f"Hubbard L={L} U={U} {k}: E_DMRG={e:.12f} ({dt:.1f}s)")
print(f"Exact (FCI) = {eex:.12f}")
