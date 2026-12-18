import time, numpy as np
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
for L in [100]:
    t0=time.time()
    driver = DMRGDriver(scratch="./tmp_hs", symm_type=SymmetryTypes.SU2, n_threads=4)
    driver.initialize_system(n_sites=L, heis_twos=1, spin=0)
    b = driver.expr_builder()
    for i in range(L - 1):
        b.add_term("(T+T)0", [i, i + 1], -np.sqrt(3) / 2)
    mpo = driver.get_mpo(b.finalize(adjust_order=False), iprint=0)
    ket = driver.get_random_mps(tag="KET", bond_dim=250, nroots=1)
    e = driver.dmrg(mpo, ket, n_sweeps=10, bond_dims=[250]*4+[500]*4, noises=[1e-5]*4+[1e-6]*2+[0], thrds=[1e-6]*4+[1e-8]*4, cutoff=1e-24, iprint=0)
    print(f"Heisenberg OBC L={L}: E={e:.10f}  E/(L-1)... per site={e/L:.6f}  (Bethe TL limit 1/4-ln2={0.25-np.log(2):.6f})  t={time.time()-t0:.1f}s")
