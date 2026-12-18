/* EN_TABLES: English copies of the generated tables and bars */
{
const $=id=>document.getElementById("en-"+id);
const runsE=[
["1 · N₂ equilibrium","STO-3G, R=1.1 Å, SU2","−107.6541224475","−107.6541224475 (FCI)","1.9×10⁻¹²","1.0 s"],
["1 · N₂ stretched","STO-3G, R=2.2 Å, SU2","−107.4448585490","−107.4448585489 (FCI)","1.7×10⁻¹⁰","0.6 s"],
["2 · Hubbard","L=8, U/t=2, half filling, SU2 / SZ","−6.225634144676","−6.225634144681 (exact diagonalization)","5×10⁻¹²","0.2 / 0.6 s"],
["3 · Heisenberg","100 sites, open boundary, SU2","−44.1277398882","−44.1277398850 (official tutorial)","3×10⁻⁹","36 s"],
["4 · Excited states","three Ag singlets of N₂, state-averaged","−107.6541, −106.9596, −106.9438","FCI singlets selected by S²","≤ 10⁻⁸ (print precision)","—"],
["5 · Large active space","N₂ 1.6 Å cc-pVDZ (10e,16o), Fiedler, M=1000","−108.9751246145","−108.9751246263 (CASCI-FCI)","1.2×10⁻⁸","40 s"],
["6 · Command line","C₂ cc-pVDZ (8e,26o), M=500","−75.7283421237","−75.7283421257 (official docs)","2×10⁻⁹","50 s"],
["7 · CASSCF","N₂ 1.4 Å cc-pVDZ CAS(10e,8o)","−108.9942358609","−108.9942358609 (PySCF FCI solver)","5×10⁻¹²","—"]];
$("runs").innerHTML=runsE.map(r=>"<tr>"+r.map((c,i)=>"<td"+(i==4?' class="ok"':"")+">"+c+"</td>").join("")+"</tr>").join("");
const lgE=x=>Math.log10(x),wE=v=>Math.max(2,(lgE(v)+3)/4.2*80);
$("cv").innerHTML=[[100,8.55,0.673],[200,1.95,0.0939],[300,0.842,0.0204],[400,0.412,0.0058]].map(([m,a,b])=>`<div class="row"><span>M = ${m}</span><div class="track"><div class="ln"><div class="bar a" style="width:${wE(a)}%"></div><i>${a} mEh</i></div><div class="ln"><div class="bar b" style="width:${wE(b)}%"></div><i>${b} mEh</i></div></div></div>`).join("");
$("scal").innerHTML=[[448,35451],[1960,8696],[2800,7419]].map(([n,t])=>`<div class="row"><span>${n} cores</span><div class="track"><div class="ln"><div class="bar b" style="width:${t/35451*70}%"></div><i>${t} s · ${(35451/t).toFixed(2)}×</i></div></div></div>`).join("");
$("corr").innerHTML=[["R = 1.1 Å (equilibrium)",157.6],["R = 2.2 Å (stretched)",693.0]].map(([n,v])=>`<div class="row" style="grid-template-columns:9.5em minmax(0,1fr)"><span>${n}</span><div class="track"><div class="ln"><div class="bar a" style="width:${v/693*70}%"></div><i>${v} mEh</i></div></div></div>`).join("")+'<p class="sub" style="margin:4px 0 0">Bar length = |E<sub>FCI</sub> − E<sub>HF</sub>|, STO-3G, measured for this report</p>';
$("dets").innerHTML=[["(6e,6o)",400,"3 KB"],["(10e,10o)",63504,"0.5 MB"],["(10e,16o)",1.91e7,"0.15 GB"],["(20e,20o)",3.41e10,"273 GB"],["(30e,30o)",2.41e16,"about 190 PB"],["(50e,50o)",1.60e28,"far beyond all storage on Earth"]].map(([n,v,m])=>`<div class="row" style="grid-template-columns:6.5em minmax(0,1fr)"><span>${n}</span><div class="track"><div class="ln"><div class="bar b" style="width:${Math.log10(v)/28*66}%"></div><i>${v<1e5?v:v.toExponential(1).replace("e+","×10^")} · ${m}</i></div></div></div>`).join("");
const glE=[
["Born–Oppenheimer approximation","玻恩-奥本海默近似","Fix the nuclei and solve only for the electrons, giving a potential energy surface"],
["basis set","基组","Atom-centred functions used to expand molecular orbitals; sets the orbital count K"],
["Hartree–Fock (RHF/UHF/GHF)","Hartree-Fock","Single-determinant mean-field method, the starting point of almost every correlated method"],
["Slater determinant","Slater 行列式","A single-configuration wavefunction that is antisymmetric"],
["second quantization","二次量子化","Describing orbital occupations with creation and annihilation operators"],
["one-/two-electron integrals (h1e, g2e)","单/双电子积分","All the numerical input of the second-quantized Hamiltonian"],
["FCIDUMP","FCIDUMP","Common text format holding the integrals, electron count and related data"],
["correlation energy","关联能","Exact energy minus the Hartree–Fock energy"],
["static / strong correlation","静态（强）关联","Several configurations carry similar weight; single-reference methods fail"],
["dynamic correlation","动态关联","Short-range electron avoidance, described by many small-weight excitations"],
["natural occupation numbers","自然轨道占据数","Eigenvalues of the 1PDM; the further from 0 and 2, the stronger the correlation"],
["reduced density matrix (1PDM, 2PDM, NPDM)","约化密度矩阵","Small matrix left after tracing out the other particles; energies and properties come from it"],
["configuration interaction / full CI","组态相互作用 / FCI","Linear combination of determinants; exact when all determinants are included"],
["active space, CAS(ne, mo)","活性空间","Exact or DMRG treatment of only a few key orbitals"],
["CASSCF","CASSCF","Optimizes the active-space wavefunction and the orbitals together"],
["NEVPT2 / CASPT2","NEVPT2 / CASPT2","Second-order perturbation theory on top of an active-space solution to recover dynamic correlation"],
["configuration state function (CSF)","组态函数","Combination of determinants with a definite total spin"],
["spin adaptation (SU2)","自旋适配","Each tensor block carries a definite total spin, giving smaller blocks and purer states"],
["irreducible representation (irrep)","不可约表示","Point-group symmetry label such as Ag or B1u"],
["singular value decomposition (SVD)","奇异值分解","Optimal low-rank factorization of any matrix; the core of DMRG truncation"],
["Schmidt decomposition","Schmidt 分解","SVD for a bipartition; squared singular values are the reduced density matrix eigenvalues"],
["entanglement (von Neumann) entropy","纠缠熵","−Σσ²lnσ², measuring entanglement between left and right blocks"],
["area law","面积定律","For gapped local systems, entanglement entropy scales with the boundary size"],
["matrix product state (MPS)","矩阵乘积态","Tensor network that writes the wavefunction as a chain of matrix products"],
["matrix product operator (MPO)","矩阵乘积算符","The same chain structure for operators such as the Hamiltonian"],
["bond dimension (M or D)","键维","Size of the index between neighbouring MPS tensors; sets accuracy and cost"],
["MPO bond dimension","MPO 键维","Index size of the operator chain; about O(K²) for the quantum chemistry Hamiltonian"],
["sweep","扫描","One pass of the active window from one end of the chain to the other"],
["two-site / one-site DMRG","两位点 / 单位点","Optimizes two tensors or one tensor at each step"],
["discarded weight (DW)","丢弃权重","Sum of squared singular values thrown away in truncation; an error indicator"],
["noise (perturbative / density matrix)","噪声","Perturbation added in early sweeps to avoid local minima or wrong sectors"],
["canonical form (L, R, S)","规范形式","Uses gauge freedom to make most tensors orthogonal"],
["environment / renormalized operators","环境","Already contracted parts to the left and right of the active window"],
["normal/complementary (NC/CN) partition","NC/CN 分区","Classic trick that splits four-index terms into products of left and right operators"],
["orbital ordering (Fiedler, GA)","轨道排序","Order of orbitals along the chain; strongly affects accuracy"],
["energy extrapolation","能量外推","Plot E against DW and extrapolate to DW → 0"],
["Davidson diagonalization","Davidson 算法","Iterative eigensolver for large matrices that needs only matrix–vector products"],
["Hubbard model","Hubbard 模型","Minimal strongly correlated electron model: hopping t plus on-site repulsion U"],
["Heisenberg model","Heisenberg 模型","Nearest-neighbour S·S spin coupling; the large-U limit of Hubbard"],
["Jordan–Wigner transformation","Jordan-Wigner 变换","Maps fermion operators to spin operators with sign strings"]];
$("glos").innerHTML=glE.map(r=>"<tr>"+r.map(c=>"<td>"+c+"</td>").join("")+"</tr>").join("");
const h10E=[[0.7,-5.076008,99.1,0.9,0.2,"1.93 / 0.07"],[0.9,-5.417021,140.6,1.6,0.2,"1.87 / 0.14"],[1.1,-5.364065,200.6,2.2,-0.3,"1.77 / 0.24"],[1.3,-5.201835,286.7,0.4,-4.0,"1.64 / 0.38"],[1.6,-4.966071,473.4,-266.2,-284.7,"1.41 / 0.60"],[2.0,-4.790989,791.2,-107.6,-140.9,"1.20 / 0.80"],[2.5,-4.725332,1148.7,-188.3,-224.7,"1.08 / 0.92"],[3.0,-4.712848,1379.4,null,null,"1.03 / 0.97"]];
const fmE=v=>v===null?"not converged":(v>0?"+":"")+v.toFixed(1),clE=v=>v===null||Math.abs(v)>1.6?' class="bad"':' class="ok"';
$("h10t").innerHTML=h10E.map(r=>`<tr><td>${r[0].toFixed(1)}</td><td>${r[1].toFixed(6)}</td><td>${fmE(r[2])}</td><td${clE(r[3])}>${fmE(r[3])}</td><td${clE(r[4])}>${fmE(r[4])}</td><td>${r[5]}</td></tr>`).join("");
$("mpoD").innerHTML=[[8,163],[12,339],[16,579],[24,1251],[32,2179]].map(([k,d])=>`<div class="row"><span>K = ${k}</span><div class="track"><div class="ln"><div class="bar b" style="width:${d/2179*70}%"></div><i>D = ${d} · D/K² = ${(d/k/k).toFixed(2)}</i></div></div></div>`).join("");
$("etht").innerHTML=[[0,0.0,0.0,0.0,118.1,"1.92 / 0.09"],[30,12.7,11.5,11.7,98.4,"1.91 / 0.10"],[60,50.1,43.9,44.7,46.7,"1.83 / 0.17"],[75,77.5,63.8,65.6,15.5,"1.66 / 0.35"],[90,129.6,72.5,77.8,-1.5,"1.00 / 1.00"]].map(r=>`<tr><td>${r[0]}°</td><td>${r[1].toFixed(1)}</td><td>${r[2].toFixed(1)}</td><td class="ok">${r[3].toFixed(1)}</td><td>${r[4].toFixed(1)}${r[0]===0?" (FCI)":""}</td><td>${r[5]}</td></tr>`).join("");
}
