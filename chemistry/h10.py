import json, numpy as np
from pyscf import gto, scf, cc
from pyblock2._pyscf.ao2mo import integrals as itg
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
out=[]
for R in [0.7,0.9,1.1,1.3,1.6,2.0,2.5,3.0]:  # Angstrom H-H spacing
    mol = gto.M(atom=[("H",(0,0,i*R)) for i in range(10)], basis="sto-6g", verbose=0)
    mf = scf.RHF(mol).run(conv_tol=1e-12)
    try:
        mcc = cc.CCSD(mf); mcc.max_cycle=200; mcc.run(); ecc = mcc.e_tot if mcc.converged else None
        et = mcc.ccsd_t() if mcc.converged else None
        ecct = ecc+et if ecc is not None else None
    except Exception as ex:
        ecc=ecct=None
    ncas, n_elec, spin, ecore, h1e, g2e, orb_sym = itg.get_rhf_integrals(mf, ncore=0, ncas=None, g2e_symm=8)
    d = DMRGDriver(scratch="./tmp_h10", symm_type=SymmetryTypes.SU2, n_threads=2)
    d.initialize_system(n_sites=ncas, n_elec=n_elec, spin=spin, orb_sym=orb_sym)
    mpo = d.get_qc_mpo(h1e=h1e, g2e=g2e, ecore=ecore, iprint=0)
    ket = d.get_random_mps(tag="H", bond_dim=200, nroots=1)
    e = d.dmrg(mpo, ket, n_sweeps=16, bond_dims=[200]*4+[400]*4, noises=[1e-4]*4+[1e-5]*4+[0], thrds=[1e-10]*8, iprint=0)
    occ = np.linalg.eigvalsh(d.get_1pdm(ket))[::-1]
    row=dict(R=R,hf=mf.e_tot,ccsd=ecc,ccsdt=ecct,dmrg=e,occ=[round(x,3) for x in occ])
    print(row, flush=True); out.append(row)
json.dump(out, open("h10.json","w"))
