import time, json, numpy as np
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
t0=time.time()
d = DMRGDriver(scratch="./tmp_cr2", symm_type=SymmetryTypes.SU2, n_threads=4, stack_mem=8*1024**3)
d.read_fcidump(filename="CR2.SVP.FCIDUMP", pg="d2h")
d.initialize_system(n_sites=d.n_sites, n_elec=d.n_elec, spin=d.spin, orb_sym=d.orb_sym)
g2full = d.unpack_g2e(d.g2e, n_sites=d.n_sites)
idx = d.orbital_reordering(d.h1e, g2full)
h1e = d.h1e[idx][:, idx]; g2e = g2full[idx][:, idx][:, :, idx][:, :, :, idx]; orb_sym = np.array(d.orb_sym)[idx]
d.initialize_system(n_sites=d.n_sites, n_elec=d.n_elec, spin=d.spin, orb_sym=orb_sym)
mpo = d.get_qc_mpo(h1e=h1e, g2e=g2e, ecore=d.ecore, iprint=0)
print("mpo built", time.time()-t0, flush=True)
ket = d.get_random_mps(tag="CR", bond_dim=250, nroots=1)
e = d.dmrg(mpo, ket, n_sweeps=12, bond_dims=[250]*4+[500]*8, noises=[1e-4]*4+[1e-5]*4+[0], thrds=[1e-6]*4+[1e-7]*8, iprint=1)
print("forward M=500", e, time.time()-t0, flush=True)
rows=[]
for M in [500,400,300,200]:
    e = d.dmrg(mpo, ket, n_sweeps=2, bond_dims=[M]*2, noises=[0]*2, thrds=[1e-7]*2, iprint=0)
    bd, dws, es = d.get_dmrg_results()
    rows.append((M, float(dws[-1]), float(e))); print("M",M,dws[-1],e,time.time()-t0, flush=True)
    json.dump(rows, open("cr2.json","w"))
