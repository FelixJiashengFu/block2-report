# block2 深度研究报告 · An in-depth report on block2

[中文](#中文) · [English](#english)

## 中文

一份讲解开源量子化学 DMRG 程序 [block2](https://github.com/block-hczhai/block2-preview) 的网页报告，中英双语，页面顶部可切换。

- **打开报告：** 直接用浏览器打开 `index.html`（数学公式用 KaTeX，从 cdnjs 加载，需要联网）。
- **内容：** 背景知识，DMRG / MPS / MPO 原理，12 节数学推导，代码架构，对称性模式，MPO 构造，并行，功能，安装，7 个实测示例，3 个化学实例（H₁₀ 解离、扭转乙烯、Cr₂），与 StackBlock、CheMPS2、QCMaquis、ITensor、TeNPy 的比较，局限，学习路线，术语表，26 条来源。
- **所有数字都实际跑过：** 基于 block2 0.5.4、PySCF 2.15.1，与 FCI 或官方结果核对。

### 目录

| 路径 | 内容 |
|---|---|
| `index.html` | 双语报告（单文件） |
| `examples/` | 7 个示例脚本（N₂、Hubbard、Heisenberg、激发态、收敛与排序、外推、CASSCF） |
| `chemistry/` | 化学实例脚本、结果 JSON 和运行日志 |
| `cli/` | C₂ 命令行（`block2main`）输入和输出 |
| `build/` | 中文原稿、英文分段稿和合成脚本 |

### 复现

```bash
python -m venv venv && . venv/bin/activate
pip install block2==0.5.4 pyscf
python examples/ex1_n2.py
```

### 重新生成双语页面

改 `build/index.zh-only.html`（中文）或 `build/en1.html`–`en5.html`（英文）后运行：

```bash
python build/assemble.py
```

脚本给英文部分的所有 id 加 `en-` 前缀，拼成一个页面，写回根目录的 `index.html`。

## English

A web report on the open-source quantum chemistry DMRG program [block2](https://github.com/block-hczhai/block2-preview), in Chinese and English with a toggle at the top of the page.

- **Open it:** open `index.html` in a browser (math is rendered with KaTeX from cdnjs, so it needs a network connection).
- **Contents:** background, DMRG / MPS / MPO theory, 12 sections of derivations, code architecture, symmetry modes, MPO construction, parallelism, features, installation, 7 verified examples, 3 chemistry cases (H₁₀ dissociation, twisted ethylene, Cr₂), comparison with StackBlock, CheMPS2, QCMaquis, ITensor and TeNPy, limitations, a learning path, a glossary and 26 sources.
- **Every number was actually run:** block2 0.5.4 and PySCF 2.15.1, checked against FCI or official results.

| Path | Contents |
|---|---|
| `index.html` | Bilingual report (single file) |
| `examples/` | 7 example scripts |
| `chemistry/` | Chemistry case scripts, result JSON and logs |
| `cli/` | C₂ command-line (`block2main`) input and output |
| `build/` | Chinese source, English parts and the assembly script |

To rebuild the page after editing `build/index.zh-only.html` or `build/en1.html`–`en5.html`, run `python build/assemble.py`.

---

Written December 2026, based on block2 0.5.4 and block2-preview master `f38caa1`.
