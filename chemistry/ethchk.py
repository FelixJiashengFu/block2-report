import numpy as np
from pyscf import gto, scf, mcscf, fci
exec(open("eth2.py").read().split("out=[]")[0])
mol = gto.M(atom=geom(0), basis="cc-pvdz", verbose=0)
mf = scf.RHF(mol).run(conv_tol=1e-10)
mc = mcscf.CASSCF(mf, 2, 2); mc.kernel()
for sp in [0,2]:
    cas = mcscf.CASCI(mf, 12, ((12+sp)//2,(12-sp)//2)); cas.fcisolver.conv_tol=1e-9
    cas.fix_spin_(ss=sp/2*(sp/2+1))
    print(sp, cas.kernel(mc.mo_coeff)[0], flush=True)
