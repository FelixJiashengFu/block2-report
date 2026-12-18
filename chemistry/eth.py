import json, numpy as np
from pyscf import gto, scf, mcscf, ao2mo
from pyblock2.driver.core import DMRGDriver, SymmetryTypes
class Solver:
    def __init__(s, M=300, spin=0): s.M=M; s.spin=spin; s.nroots=1
    def kernel(s, h1, h2, norb, nelec, ci0=None, ecore=0, **kw):
        na, nb = nelec if isinstance(nelec,(tuple,list)) else ((nelec+1)//2, nelec//2)
        d = DMRGDriver(scratch="./tmp_eth", symm_type=SymmetryTypes.SU2, n_threads=2)
        d.initialize_system(n_sites=norb, n_elec=na+nb, spin=s.spin)
        mpo = d.get_qc_mpo(h1e=h1, g2e=ao2mo.restore(1,h2,norb), ecore=ecore, iprint=0)
        ket = d.get_random_mps(tag="E", bond_dim=s.M//2, nroots=1)
        e = d.dmrg(mpo, ket, n_sweeps=14, bond_dims=[s.M//2]*4+[s.M]*4, noises=[1e-4]*4+[1e-5]*4+[0], thrds=[1e-9]*8, iprint=0)
        s.d=d; return e, ket
    def make_rdm1(s, ket, norb, nelec): return s.d.get_1pdm(ket)
    def make_rdm12(s, ket, norb, nelec): return s.d.get_1pdm(ket), s.d.get_2pdm(ket).transpose(0,3,1,2)
def geom(theta):
    cc, ch, a = 1.339, 1.086, np.deg2rad(121.2)
    y, z = ch*np.sin(a), ch*np.cos(a)
    t = np.deg2rad(theta)
    at = [("C",(0,0,-cc/2)),("C",(0,0,cc/2)),
          ("H",(0, y,-cc/2+z)),("H",(0,-y,-cc/2+z)),
          ("H",( y*np.sin(t), y*np.cos(t), cc/2-z)),("H",(-y*np.sin(t),-y*np.cos(t), cc/2-z))]
    return at
out=[]; mo_prev=None
for th in [0,30,60,75,90]:
    mol = gto.M(atom=geom(th), basis="cc-pvdz", verbose=0)
    mf = scf.RHF(mol).run(conv_tol=1e-10)
    mc = mcscf.CASSCF(mf, 12, 12); mc.fcisolver = Solver(300, 0); mc.conv_tol=1e-8
    es = mc.kernel()[0]
    occ = np.linalg.eigvalsh(mc.fcisolver.make_rdm1(mc.ci,12,12))[::-1]
    # triplet at same geometry (CASSCF with spin=2)
    mt = mcscf.CASSCF(mf, 12, (7,5)); mt.fcisolver = Solver(300, 2); mt.conv_tol=1e-8
    et = mt.kernel()[0]
    row=dict(theta=th, rhf=mf.e_tot, cas_s=es, cas_t=et, occ=[round(x,3) for x in occ[4:8]])
    print(row, flush=True); out.append(row)
json.dump(out, open("eth.json","w"), default=float)
