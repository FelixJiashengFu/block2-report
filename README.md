<div align="center">

# block2 深度研究报告
### An in-depth, hands-on report on the block2 DMRG program

**中文** · [English](#english)

![block2](https://img.shields.io/badge/block2-0.5.4-0b4f8a)
![PySCF](https://img.shields.io/badge/PySCF-2.15.1-0b4f8a)
![Python](https://img.shields.io/badge/Python-3.13-0b4f8a)
![语言](https://img.shields.io/badge/语言-中文%20%7C%20English-c1121f)
![核对](https://img.shields.io/badge/示例-全部实算并与精确解核对-2e7d32)

</div>

> 一份讲解开源量子化学 DMRG 程序 **[block2](https://github.com/block-hczhai/block2-preview)** 的网页报告：从“为什么需要 DMRG”讲到 MPS/MPO 的数学推导，再到源码架构、并行策略、安装、7 个实测示例和 3 个化学实例。中英双语，页面顶部一键切换。
>
> **报告里的每个数字都是实际跑出来的**，并与 FCI、精确对角化或官方文档的结果逐一核对。

---

## 目录

- [快速开始](#快速开始)
- [报告里有什么](#报告里有什么)
- [核心结论](#核心结论)
- [实测结果一览](#实测结果一览)
- [化学实例](#化学实例)
- [仓库结构](#仓库结构)
- [复现计算](#复现计算)
- [重新生成双语页面](#重新生成双语页面)
- [踩过的坑](#踩过的坑)
- [什么是核实过的，什么没有](#什么是核实过的什么没有)
- [延伸阅读](#延伸阅读)
- [引用 block2](#引用-block2)
- [致谢与说明](#致谢与说明)
- [English](#english)

---

## 快速开始

```bash
git clone https://github.com/FelixJiashengFu/block2-report.git
cd block2-report
open index.html          # macOS；Linux 用 xdg-open，Windows 用 start
```

`index.html` 是一个独立文件，不需要服务器。数学公式用 [KaTeX](https://katex.org) 渲染，从 cdnjs 加载，所以第一次打开需要联网。

页面右上角的 **中文 / EN** 和右下角的浮动按钮都能切换语言，上次的选择会被记住。

---

## 报告里有什么

| 部分 | 内容 | 适合谁 |
|---|---|---|
| **背景知识** | 玻恩-奥本海默近似、基组、Hartree-Fock、二次量子化、关联能、静态与动态关联、FCI 的指数墙、活性空间、SVD 与纠缠 | 学过本科量子化学、没接触过张量网络 |
| **为什么要 DMRG / 原理** | 行列式数目爆炸的量级、面积定律、MPS 为什么适合一维“轨道链” | 想先建立直觉 |
| **数学推导**（12 节） | Schmidt 分解、Eckart-Young 定理、TT-SVD、规范形式、MPO 的 $O(K^2)$ 键维、NC/CN 分区、两位点 DMRG、Davidson、噪声、丢弃权重外推、SU(2) 与 Wigner-Eckart、轨道熵与 Fiedler 排序 | 想真正看懂算法 |
| **block2 本身** | 头文件式 C++11 模板核心、pybind11 绑定、`DMRGDriver`、`block2main`；9 种 `SymmetryTypes`；四种 MPO 构造；五层并行；功能全景；安装 | 准备上手用 |
| **实测示例**（7 个） | N₂、Hubbard、Heisenberg、激发态、大活性空间、命令行、DMRG-CASSCF | 想照着跑 |
| **收敛与排序** | 同一个 M，Fiedler 排序让误差小 70 倍；外推对取点非常敏感 | 做生产计算 |
| **化学实例**（3 个） | H₁₀ 断键、扭转乙烯双自由基、Cr₂ 二聚体 | 想知道 DMRG 在哪里不可替代 |
| **比较** | 与 StackBlock、pyblock3、CheMPS2、QCMaquis、ITensor、TeNPy 的定性比较；GPU 现状 | 选工具 |
| **局限 / 学习路线 / 贡献建议** | 已知问题、六周学习计划、四个适合入门的 PR 方向 | 想深入或参与开发 |
| **术语表与来源** | 40 条中英术语，26 条带 DOI 的来源 | 查阅 |

---

## 核心结论

1. **轨道排序是免费的精度。** Python 驱动默认**不**重排轨道。N₂ (10e,16o) 在 M=400 时，默认顺序误差 0.41 mEh，调用 `driver.orbital_reordering(h1e, g2e)`（Fiedler 向量）后降到 0.0058 mEh，约 70 倍。
2. **外推要挑点。** 同一组数据，用 5 个点线性外推比 FCI 低 1.35 mEh，用最大的 4 个点偏差 0.011 mEh，3 个点 0.18 mEh。只用大 M、丢弃权重小、已收敛的点。
3. **CCSD(T) 在断键区会给出“过低”的错误能量。** H₁₀ 在 1.6 Å 时，CCSD(T) 比精确值低 285 mEh。如果拿它当 ML 力场的训练标签，误差会悄悄进入模型。
4. **非单重态和激发态要换随机种子复算。** 乙烯 0° 三重态用默认随机初猜收敛到错误的态（高 150 mEh），换三个种子都对。
5. **MPO 键维实测约 $2K^2$。** K = 8、12、16、24、32 时 D = 163、339、579、1251、2179。
6. **block2 主仓库没有 GPU 代码。** 搜索 CUDA、cuBLAS、HIP、SYCL 均无结果；GPU DMRG 的代表工作来自其他程序。
7. **许可证：** 源码文件头为 LGPLv3 或更高版本（2026-11-10 的提交）。这是按文件头的阅读，不是法律意见。

---

## 实测结果一览

环境：4 核 Linux 容器，Python 3.13，block2 0.5.4，PySCF 2.15.1，numpy 2.5.5。

| # | 体系 | DMRG 能量 (Eh) | 参考值 (Eh) | 差 | 用时 |
|---|---|---|---|---|---|
| 1 | N₂ 平衡，STO-3G，SU2 | −107.6541224475 | −107.6541224475 (FCI) | 1.9×10⁻¹² | 1.0 s |
| 1 | N₂ 拉伸 2.2 Å | −107.4448585490 | −107.4448585489 (FCI) | 1.7×10⁻¹⁰ | 0.6 s |
| 2 | Hubbard L=8，U/t=2，半满 | −6.225634144676 | −6.225634144681 (精确对角化) | 5×10⁻¹² | 0.2 s |
| 3 | Heisenberg 100 位点 | −44.1277398882 | −44.1277398850 (官方教程) | 3×10⁻⁹ | 36 s |
| 4 | N₂ 三个 Ag 单重态 | −107.6541, −106.9596, −106.9438 | FCI（按 S² 筛选） | ≤10⁻⁸ | — |
| 5 | N₂ 1.6 Å cc-pVDZ (10e,16o)，M=1000 | −108.9751246145 | −108.9751246263 (CASCI-FCI) | 1.2×10⁻⁸ | 40 s |
| 6 | C₂ cc-pVDZ (8e,26o)，命令行，M=500 | −75.7283421237 | −75.7283421257 (官方文档) | 2×10⁻⁹ | 50 s |
| 7 | N₂ 1.4 Å CAS(10e,8o) DMRG-CASSCF | −108.9942358609 | −108.9942358609 (PySCF FCI 求解器) | 5×10⁻¹² | — |

**收敛与排序（N₂ 1.6 Å，(10e,16o)，与 FCI 的误差，mEh）**

| M | 默认顺序 | Fiedler 重排 |
|---|---|---|
| 100 | 8.55 | 0.673 |
| 200 | 1.95 | 0.0939 |
| 300 | 0.842 | 0.0204 |
| 400 | 0.412 | 0.0058 |

化学精度（1.6 mEh）：默认顺序要到 M=300 才过线，重排后 M=100 就过线。

---

## 化学实例

### A · H₁₀ 线性链：耦合簇在断键区崩溃

STO-6G，R = 0.7–3.0 Å。10 个轨道的 DMRG 在 M=400 就是精确的（与 PySCF FCI 差 ≤ 6×10⁻⁷ Eh）。

| R (Å) | DMRG = FCI (Eh) | RHF 误差 | CCSD 误差 | CCSD(T) 误差 | HONO / LUNO |
|---|---|---|---|---|---|
| 0.7 | −5.076008 | +99.1 | +0.9 | +0.2 | 1.93 / 0.07 |
| 1.1 | −5.364065 | +200.6 | +2.2 | −0.3 | 1.77 / 0.24 |
| 1.3 | −5.201835 | +286.7 | +0.4 | **−4.0** | 1.64 / 0.38 |
| 1.6 | −4.966071 | +473.4 | **−266.2** | **−284.7** | 1.41 / 0.60 |
| 3.0 | −4.712848 | +1379.4 | 不收敛 | 不收敛 | 1.03 / 0.97 |

误差单位 mEh。耦合簇不是变分方法，“更低”在这里意味着“更错”。

### B · 扭转乙烯：π 键扭断成双自由基

cc-pVDZ，CASSCF(2,2) 轨道 + DMRG-CASCI(12e,12o)，每个点都与 FCI 核对。

| θ | RHF | CAS(2,2) | DMRG (12,12) | T − S | π / π* 占据 |
|---|---|---|---|---|---|
| 0° | 0.0 | 0.0 | 0.0 | 118.1 | 1.92 / 0.09 |
| 60° | 50.1 | 43.9 | 44.7 | 46.7 | 1.83 / 0.17 |
| 90° | **129.6** | 72.5 | **77.8** | −1.5 | 1.00 / 1.00 |

单位 kcal/mol。RHF 把能垒高估约 52 kcal/mol；90° 时三重态略低于单重态，符合 Hund 规则。

### C · Cr₂：远未收敛也是一种结论

用 block2 仓库自带的 `data/CR2.SVP.FCIDUMP`（48e, 42o，1.68 Å），SU2 + Fiedler，M 最大 500：

| 阶段 | M | 丢弃权重 | 能量 (Eh) |
|---|---|---|---|
| 再扫 2 轮 | 500 | 7.9×10⁻⁴ | −2086.47553 |
| 反向 | 400 | 1.1×10⁻³ | −2086.47667 |
| 反向 | 300 | 1.4×10⁻³ | −2086.47042 |
| 反向 | 200 | 1.8×10⁻³ | −2086.45505 |

M=400 反而比 M=500 低，说明 M=500 还没收敛到该 M 下的极小值，这时不能外推。作为对比，2022 年 Larsson、翟焕琛、Umrigar、Chan 用 block2 研究 Cr₂ 时 M 用到 28000。

---

## 仓库结构

```text
block2-report/
├── index.html              双语报告（单文件，浏览器直接打开）
├── examples/               7 个示例
│   ├── ex1_n2.py           N₂ STO-3G，SU2 与 SZ，对比 FCI
│   ├── ex2_hubbard.py      一维 Hubbard，自定义哈密顿量（expr_builder）
│   ├── ex3_heis.py         100 位点 Heisenberg 链
│   ├── ex4_excited.py      态平均激发态
│   ├── ex5_conv.py         默认轨道顺序下的收敛
│   ├── ex5b.py             Fiedler 重排，M 到 1000
│   ├── ex6_extrap.py       丢弃权重外推（ex6.json 为结果）
│   └── ex7_casscf.py       进程内 DMRG-CASSCF 求解器（不依赖 dmrgscf 插件）
├── chemistry/              化学实例
│   ├── h10.py              H₁₀ 解离，对比 RHF / CCSD / CCSD(T)
│   ├── eth2.py, eth3.py    扭转乙烯（eth3 为报告采用的版本）
│   ├── ethT.py             三重态换随机种子
│   ├── ethchk.py           小空间 FCI 核对
│   ├── eth.py              早期全 CASSCF 版本，太慢，已弃用
│   ├── cr2.py              Cr₂ (48e,42o)
│   └── *.json, *.log       结果与运行日志
├── cli/                    C₂ 命令行 block2main 的 dmrg.conf、输出和计时
└── build/                  页面源文件
    ├── index.zh-only.html  中文原稿
    ├── en1.html … en5.html 英文分段稿
    ├── en_js.js            英文版表格与条形图
    ├── toggle.js           语言切换
    └── assemble.py         合成脚本
```

---

## 复现计算

```mermaid
flowchart LR
  A[PySCF<br/>RHF / CASSCF] --> B[单、双电子积分<br/>h1e, g2e]
  B --> C[可选：Fiedler 轨道排序]
  C --> D[构造 MPO<br/>get_qc_mpo]
  D --> E[随机 MPS 初猜]
  E --> F[两位点 DMRG 扫描<br/>M 递增 + 噪声递减]
  F --> G[反向扫描<br/>M 递减，记录丢弃权重]
  G --> H[E 对 DW 外推<br/>与 FCI 核对]
```

**1. 安装环境**

```bash
python -m venv venv && . venv/bin/activate
pip install block2==0.5.4 pyscf numpy scipy
```

需要 MPI 时装 `block2-mpi`，**不要**和 `block2` 同时装（官方文档警告混用会得到错误结果）。

**2. 跑示例**（每个脚本在自己的目录里运行，临时文件写在当前目录的 `tmp_*` 下）

```bash
cd examples
python ex1_n2.py          # 约 2 秒
python ex2_hubbard.py
python ex3_heis.py        # 约 36 秒
python ex5b.py            # 一两分钟，含 27 秒的 CASCI-FCI
```

**3. 跑化学实例**

```bash
cd chemistry
python h10.py             # H₁₀ 八个键长
python eth3.py            # 扭转乙烯，五个角度
```

Cr₂ 和 C₂ 需要 block2 仓库里的积分文件：

```bash
curl -LO https://raw.githubusercontent.com/block-hczhai/block2-preview/master/data/CR2.SVP.FCIDUMP
python cr2.py             # 4 核要十几到二十分钟，脚本设了 8 GB stack_mem

cd ../cli
curl -LO https://raw.githubusercontent.com/block-hczhai/block2-preview/master/data/C2.CAS.PVDZ.FCIDUMP.ORIG
block2main dmrg.conf > dmrg.out
```

线程数在各脚本的 `n_threads=` 里改；内存不够时调 `stack_mem=`。

---

## 重新生成双语页面

```bash
python build/assemble.py
```

脚本做四件事：

1. 读入 `build/index.zh-only.html`，包进 `<div id="L-zh">`；
2. 拼接 `en1`–`en5`，给所有 `id`、`href="#…"`、`url(#…)` 加 `en-` 前缀，包进 `<div id="L-en" hidden>`；
3. 把 `en_js.js`（英文表格）和 `toggle.js`（切换逻辑）插进页面脚本；
4. 写回根目录的 `index.html`。

改中文就改 `index.zh-only.html`，改英文就改对应的 `enN.html`，然后重新运行。

---

## 踩过的坑

| 问题 | 现象 | 解决 |
|---|---|---|
| SU2 模式下算轨道熵 | `get_orbital_entropies` 报 `TypeError: int() argument must be ... not 'list'` | 改用 SZ 模式或先 `mps_change_to_sz`；论文说明互信息目前只支持非自旋适配 MPS |
| Python 驱动不排序 | 同样 M，误差大两个数量级 | 显式调用 `driver.orbital_reordering(h1e, g2e)` |
| `orbital_reordering` 报错 | 传入的是压缩的 8 重对称积分 | 先 `d.unpack_g2e(d.g2e, n_sites=...)` |
| 三重态卡在错误的态 | 比 FCI 高 150 mEh，加大噪声也无效 | 换随机种子：`d.bw.b.Random.rand_seed(seed)` |
| FCI 激发态漏根 | PySCF `fix_spin_` 下少了一个单重态 | 不加限制求多个根，再按 S² 筛选 |
| 外推结果比 FCI 还低 | 用了小 M、未收敛的点 | 只用大 M 的 3–4 个点，并报告外推误差 |
| `dmrgscf` 插件 | 不在 PyPI，要手写 `settings.py` | 用 `ex7_casscf.py` 里的进程内求解器 |

---

## 什么是核实过的，什么没有

**核实过：**
- 克隆 block2-preview master（`f38caa1`）后逐个阅读源码、README、文档源文件和 `CITATIONS.bib`；
- 2021 年并行论文和 2023 年软件论文的 arXiv 全文；
- 7 个示例和 3 个化学实例里的全部数字。

**没有完全核实或需要注意：**
- “约 20 万行代码”是论文的说法，我数到约 18 万行，口径可能不同；
- QCMaquis 的主要引用来自其仓库说明，没有打开论文；两篇 GPU 论文只读了 arXiv 摘要页；
- ITensor、TeNPy、CheMPS2 的许可证没有核对；
- 没有运行：MPI 版本、时间演化、格林函数、NEVPT2、自旋轨道耦合、遗传算法排序。

---

## 延伸阅读

1. S. R. White, *Phys. Rev. Lett.* **69**, 2863 (1992) — DMRG 原始论文
2. U. Schollwöck, *Ann. Phys.* **326**, 96 (2011) — MPS 时代的 DMRG
3. G. K.-L. Chan, S. Sharma, *Annu. Rev. Phys. Chem.* **62**, 465 (2011) — 量子化学中的 DMRG
4. R. Olivares-Amaya *et al.*, *J. Chem. Phys.* **142**, 034102 (2015) — 从头算 DMRG 实践
5. G. K.-L. Chan *et al.*, *J. Chem. Phys.* **145**, 014102 (2016) — MPO 与从头算 DMRG
6. H. Zhai, G. K.-L. Chan, *J. Chem. Phys.* **154**, 224116 (2021) — 低通信并行 DMRG
7. 官方文档与教程：<https://block2.readthedocs.io>

完整的 26 条来源在报告最后一节。

---

## 引用 block2

如果你在研究中使用 block2，请引用其软件论文：

```bibtex
@article{zhai2023block2,
  title   = {Block2: A comprehensive open source framework to develop and apply
             state-of-the-art DMRG algorithms in electronic structure and beyond},
  author  = {Zhai, Huanchen and Larsson, Henrik R. and Lee, Seunghoon and Cui, Zhi-Hao
             and others and Chan, Garnet Kin-Lic},
  journal = {The Journal of Chemical Physics},
  volume  = {159},
  pages   = {234801},
  year    = {2023},
  doi     = {10.1063/5.0180424}
}
```

block2 仓库里的 `CITATIONS.bib` 列出了按功能对应的全部论文。

---

## 致谢与说明

- block2 由翟焕琛（Huanchen Zhai）、Garnet Chan 课题组及贡献者开发。本仓库是独立的学习与研究笔记，与 block2 开发者没有关联。
- 报告写于 2026 年 12 月 18 日，基于 block2 0.5.4 和 block2-preview master `f38caa1`。版本更新后部分行为可能变化。
- 本仓库暂未附带许可证。

---

<a id="english"></a>

<div align="center">

## English

</div>

> A web report on **[block2](https://github.com/block-hczhai/block2-preview)**, the open-source quantum chemistry DMRG program. It runs from "why DMRG at all" through the mathematics of MPS and MPO, then into the source architecture, parallelism, installation, 7 verified examples and 3 chemistry cases. Chinese and English, switchable at the top of the page.
>
> **Every number in the report was actually computed** and checked against FCI, exact diagonalization or official documentation.

### Quick start

```bash
git clone https://github.com/FelixJiashengFu/block2-report.git
cd block2-report
open index.html          # macOS; use xdg-open on Linux, start on Windows
```

`index.html` is self-contained and needs no server. Math is rendered with KaTeX from cdnjs, so the first load needs a network connection. Switch language with **中文 / EN** at the top right or the floating button at the bottom right; your choice is remembered.

### What the report covers

| Part | Contents |
|---|---|
| **Background** | Born–Oppenheimer, basis sets, Hartree–Fock, second quantization, correlation energy, static vs dynamic correlation, the FCI exponential wall, active spaces, SVD and entanglement |
| **Why DMRG / theory** | How fast determinant counts explode, the area law, why MPS suits a 1D "orbital chain" |
| **Derivations** (12 sections) | Schmidt decomposition, Eckart–Young, TT-SVD, canonical forms, $O(K^2)$ MPO bond dimension, NC/CN partition, two-site DMRG, Davidson, noise, discarded-weight extrapolation, SU(2) and Wigner–Eckart, orbital entropy and Fiedler ordering |
| **block2 itself** | Header-only C++11 template core, pybind11 bindings, `DMRGDriver`, `block2main`; 9 `SymmetryTypes`; four MPO construction schemes; five levels of parallelism; features; installation |
| **Examples** (7) | N₂, Hubbard, Heisenberg, excited states, large active space, command line, DMRG-CASSCF |
| **Convergence & ordering** | At the same M, Fiedler ordering cuts the error 70×; extrapolation is very sensitive to which points you use |
| **Chemistry cases** (3) | H₁₀ bond breaking, twisted ethylene diradical, the Cr₂ dimer |
| **Comparison** | StackBlock, pyblock3, CheMPS2, QCMaquis, ITensor, TeNPy; GPU status |
| **Limitations, learning path, contributing** | Known issues, a six-week plan, four starter-PR ideas |
| **Glossary & sources** | 40 bilingual terms, 26 sources with DOIs |

### Key findings

1. **Orbital ordering is free accuracy.** The Python driver does **not** reorder by default. For N₂ (10e,16o) at M=400 the error drops from 0.41 mEh to 0.0058 mEh after `driver.orbital_reordering(h1e, g2e)`, about 70×.
2. **Choose extrapolation points carefully.** From the same data, a 5-point linear fit lands 1.35 mEh *below* FCI; the largest 4 points give 0.011 mEh, 3 points 0.18 mEh.
3. **CCSD(T) gives wrongly low energies when bonds break.** For H₁₀ at 1.6 Å it is 285 mEh below the exact value. Used as ML force-field labels, that error silently enters the model.
4. **Re-run non-singlet and excited states with different random seeds.** The 0° ethylene triplet got stuck 150 mEh too high with the default initial guess; three other seeds all gave the right answer.
5. **The MPO bond dimension is about $2K^2$.** D = 163, 339, 579, 1251, 2179 for K = 8, 12, 16, 24, 32.
6. **There is no GPU code in the block2 main repository.**
7. **License:** source headers are LGPLv3 or later (commit of 2026-11-10). This reading of the headers is not legal advice.

### Results at a glance

Environment: 4-core Linux container, Python 3.13, block2 0.5.4, PySCF 2.15.1, numpy 2.5.5.

| # | System | DMRG energy (Eh) | Reference (Eh) | Difference | Time |
|---|---|---|---|---|---|
| 1 | N₂ equilibrium, STO-3G, SU2 | −107.6541224475 | −107.6541224475 (FCI) | 1.9×10⁻¹² | 1.0 s |
| 1 | N₂ stretched to 2.2 Å | −107.4448585490 | −107.4448585489 (FCI) | 1.7×10⁻¹⁰ | 0.6 s |
| 2 | Hubbard L=8, U/t=2, half filling | −6.225634144676 | −6.225634144681 (exact diag.) | 5×10⁻¹² | 0.2 s |
| 3 | Heisenberg, 100 sites | −44.1277398882 | −44.1277398850 (official tutorial) | 3×10⁻⁹ | 36 s |
| 4 | Three Ag singlets of N₂ | −107.6541, −106.9596, −106.9438 | FCI (filtered by S²) | ≤10⁻⁸ | — |
| 5 | N₂ 1.6 Å cc-pVDZ (10e,16o), M=1000 | −108.9751246145 | −108.9751246263 (CASCI-FCI) | 1.2×10⁻⁸ | 40 s |
| 6 | C₂ cc-pVDZ (8e,26o), CLI, M=500 | −75.7283421237 | −75.7283421257 (official docs) | 2×10⁻⁹ | 50 s |
| 7 | N₂ 1.4 Å CAS(10e,8o) DMRG-CASSCF | −108.9942358609 | −108.9942358609 (PySCF FCI solver) | 5×10⁻¹² | — |

**Chemistry cases, in short**

- **H₁₀ chain (STO-6G):** near equilibrium CCSD(T) is within 0.3 mEh; at 1.3 Å it is 4 mEh too low; at 1.6 Å CCSD is 266 mEh and CCSD(T) 285 mEh too low; at 3.0 Å CCSD does not converge. HONO/LUNO occupations go from 1.93/0.07 to 1.03/0.97.
- **Twisted ethylene (cc-pVDZ, DMRG-CASCI(12e,12o) on CAS(2,2) orbitals):** RHF overestimates the 90° barrier as 129.6 kcal/mol against 77.8 from DMRG; at 90° π/π* occupations are 1.00/1.00 and the triplet lies 1.5 kcal/mol below the singlet.
- **Cr₂ (48e,42o) from block2's `data/CR2.SVP.FCIDUMP`:** at M ≤ 500 it is far from converged (M=400 comes out lower than M=500), so no extrapolation is meaningful. Published block2 work on Cr₂ used M up to 28000.

### Reproducing the calculations

```bash
python -m venv venv && . venv/bin/activate
pip install block2==0.5.4 pyscf numpy scipy

cd examples && python ex1_n2.py
cd ../chemistry && python h10.py && python eth3.py
```

Run each script from its own folder; scratch files go to `tmp_*` there. For Cr₂ and C₂, download `CR2.SVP.FCIDUMP` and `C2.CAS.PVDZ.FCIDUMP.ORIG` from block2's `data/` folder (commands in the Chinese section above). Install `block2-mpi` for MPI, and never alongside `block2`.

### Rebuilding the bilingual page

Edit `build/index.zh-only.html` (Chinese) or `build/en1.html`–`en5.html` (English), then run `python build/assemble.py`. It prefixes every English `id`, `href="#…"` and `url(#…)` with `en-`, merges both languages with the toggle and English table scripts, and writes `index.html` at the repository root.

### Pitfalls found along the way

- `get_orbital_entropies` fails in SU2 mode with an unhelpful `TypeError`; use SZ mode.
- `orbital_reordering` needs unpacked integrals: `d.unpack_g2e(d.g2e, n_sites=...)`.
- A stuck triplet is fixed by changing the seed: `d.bw.b.Random.rand_seed(seed)`.
- The `pyscf/dmrgscf` plugin is not on PyPI; `examples/ex7_casscf.py` is a lightweight in-process alternative.

### What was and was not verified

Verified: the source at master `f38caa1`, the full arXiv texts of the 2021 and 2023 papers, and every number in the examples and chemistry cases. Not fully verified: the "about 200,000 lines" figure (I counted about 180,000), the QCMaquis citation (taken from its repository), the two GPU papers (abstract pages only), and licenses of the other programs. Not run: the MPI build, time evolution, Green's functions, NEVPT2, spin–orbit coupling, genetic-algorithm ordering.

### Citing block2

Please cite H. Zhai *et al.*, *J. Chem. Phys.* **159**, 234801 (2023), [doi:10.1063/5.0180424](https://doi.org/10.1063/5.0180424) (BibTeX in the Chinese section above), plus the feature-specific papers in block2's `CITATIONS.bib`.

### Notes

block2 is developed by Huanchen Zhai, the Chan group and contributors. This repository is independent study and research notes and is not affiliated with the block2 developers. Written December 18, 2026, against block2 0.5.4 and block2-preview master `f38caa1`. No license is attached yet.
