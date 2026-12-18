import json, time, numpy as np
from pyscf import gto, scf, mcscf
from pyblock2._pyscf.ao2mo import integrals as itg
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
def geom(theta):
    cc, ch, a = 1.339, 1.086, np.deg2rad(121.2)
    y, z = ch*np.sin(a), ch*np.cos(a); t = np.deg2rad(theta)
    return [("C",(0,0,-cc/2)),("C",(0,0,cc/2)),("H",(0,y,-cc/2+z)),("H",(0,-y,-cc/2+z)),
            ("H",(y*np.sin(t),y*np.cos(t),cc/2-z)),("H",(-y*np.sin(t),-y*np.cos(t),cc/2-z))]
out=[]
for th in [0,30,60,75,90]:
    t0=time.time()
    mol = gto.M(atom=geom(th), basis="cc-pvdz", verbose=0)
    mf = scf.RHF(mol).run(conv_tol=1e-10)
    mc = mcscf.CASSCF(mf, 2, 2); mc.kernel()
    row=dict(theta=th, rhf=mf.e_tot, cas22=mc.e_tot)
    for spin, tag in [(0,"S"),(2,"T")]:
        ncas, n_elec, sp, ecore, h1e, g2e, orb_sym = itg.get_rhf_integrals(mf if False else mc._scf.__class__(mol).set(mo_coeff=mc.mo_coeff, mo_occ=mf.mo_occ, e_tot=0) if False else mf, ncore=2, ncas=12, g2e_symm=8) if False else (None,)*7
        # build integrals on CASSCF(2,2) orbitals: 2 core (C 1s), 12 active (valence)
        from pyscf import ao2mo
        c = mc.mo_coeff; ncore=2; nact=12
        cas = mcscf.CASCI(mf, nact, 12); cas.mo_coeff = c
        h1e, ecore = cas.get_h1eff(c); g2e = ao2mo.restore(1, cas.get_h2eff(c), nact)
        d = DMRGDriver(scratch="./tmp_eth2", symm_type=SymmetryTypes.SU2, n_threads=4)
        d.initialize_system(n_sites=nact, n_elec=12, spin=spin)
        mpo = d.get_qc_mpo(h1e=h1e, g2e=g2e, ecore=ecore, iprint=0)
        ket = d.get_random_mps(tag="E"+tag, bond_dim=200, nroots=1)
        e = d.dmrg(mpo, ket, n_sweeps=16, bond_dims=[200]*4+[400]*4, noises=[1e-4]*4+[1e-5]*4+[0], thrds=[1e-9]*8, iprint=0)
        row["dmrg_"+tag]=e
        if tag=="S":
            occ=np.linalg.eigvalsh(d.get_1pdm(ket))[::-1]; row["occ"]=[round(float(x),3) for x in occ[4:8]]
    row["t"]=round(time.time()-t0,1)
    print(row, flush=True); out.append(row)
    json.dump(out, open("eth2.json","w"))
