import json, time, numpy as np
from pyscf import gto, scf, mcscf, ao2mo
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
exec(open("eth2.py").read().split("out=[]")[0])
out=[]
for th in [0,30,60,75,90]:
    t0=time.time()
    mol = gto.M(atom=geom(th), basis="cc-pvdz", verbose=0)
    mf = scf.RHF(mol).run(conv_tol=1e-10)
    mc = mcscf.CASSCF(mf, 2, 2); mc.kernel()
    cas = mcscf.CASCI(mf, 12, 12)
    h1e, ecore = cas.get_h1eff(mc.mo_coeff); g2e = ao2mo.restore(1, cas.get_h2eff(mc.mo_coeff), 12)
    row=dict(theta=th, rhf=float(mf.e_tot), cas22=float(mc.e_tot))
    for sp,tag in [(0,"S"),(2,"T")]:
        d = DMRGDriver(scratch="./tmp_eth3", symm_type=SymmetryTypes.SU2, n_threads=4)
        d.initialize_system(n_sites=12, n_elec=12, spin=sp)
        mpo = d.get_qc_mpo(h1e=h1e, g2e=g2e, ecore=ecore, iprint=0)
        ket = d.get_random_mps(tag="E"+tag, bond_dim=200, nroots=1)
        e = d.dmrg(mpo, ket, n_sweeps=20, bond_dims=[200]*4+[400]*8, noises=[1e-3]*4+[1e-4]*4+[1e-5]*4+[0], thrds=[1e-9]*12, iprint=0)
        row["dmrg_"+tag]=float(e)
        if tag=="S":
            occ=np.linalg.eigvalsh(d.get_1pdm(ket))[::-1]; row["occ"]=[round(float(x),3) for x in occ[4:8]]
        c2 = mcscf.CASCI(mf, 12, ((12+sp)//2,(12-sp)//2)); c2.fcisolver.conv_tol=1e-9; c2.fix_spin_(ss=sp/2*(sp/2+1)); c2.verbose=0
        row["fci_"+tag]=float(c2.kernel(mc.mo_coeff)[0])
    row["t"]=round(time.time()-t0,1)
    print(row, flush=True); out.append(row); json.dump(out, open("eth3.json","w"))
