# 互无偏基使跨测量基平均的香农熵波动最小

[English](README.md)

对同一个 Haar 随机纯态，用几组固定的正交基分别计算香农测量熵，再取平均。换一个随机态，平均熵会改变。本文给出方差差值的精确公式，并证明，只要该维数下存在指定组数的两两互无偏基，方差恰好在这些基上达到最小。取完整的 **d + 1** 组基，就得到 Puchała 等人 2015 年提出的猜想 2。[原论文](https://doi.org/10.1103/PhysRevA.92.032109)

| 文件 | 内容 |
| --- | --- |
| [Letter](paper/letter.pdf) · [LaTeX 源码](paper/letter.tex) | 纯态主定理、等号条件、方差下界及 Pauli 三组测量的例子 |
| [补充材料](paper/supplement.pdf) · [LaTeX 源码](paper/supplement.tex) | 积分与级数细节、诱导混态、正阶 Tsallis 熵，以及单量子比特的闭式结果和数值复核 |
| [Lean 证明](lean/CheckedKernel.lean) | 纯态证明中的有限求和不等式及其等号条件 |
| [纯态核验](scripts/verify_entropy.py) · [混态核验](scripts/verify_induced.py) | 分别在布洛赫球面和球体内积分，对照解析结果 |

## 如何复核

从仓库根目录执行以下命令。Python 脚本仅使用标准库，Lean 使用 `lean-toolchain` 指定的 4.30.0 版本。

```sh
python scripts/verify_entropy.py
python scripts/verify_induced.py
lean lean/CheckedKernel.lean
```

三组 Pauli 基给出的解析方差约为 **0.000165934788 nat²**，重复同一组基则约为 **0.035021977717 nat²**。脚本默认逐步提高积分分辨率，并将积分结果与解析值并排显示。Lean 已检查纯态重叠核的凸性步骤和等号判据。高斯径向分解、积分与熵方差公式由手稿中的解析推导支撑。

混态脚本比较夹角余弦为 3/5 的两根测量轴与正交测量轴，分别检验半阶 Tsallis 熵、香农熵和二阶 Tsallis 熵。二阶方差差值精确等于 9/3500。正文另给出一个五维预言：Serino 等人图 2 中的两组互无偏基三元组有不同的熵和分布下尾，但以比特表示的熵和方差都约为 0.13362082557 bit²。[五维测量研究](https://doi.org/10.1103/v24q-sl6n)

两份论文均采用 REVTeX 4.2 源码。随附的 PDF 是从这些源码排版的阅读版。要得到原生 REVTeX 输出，安装 TeX Live 和 latexmk 后，在 `paper/` 目录执行 `latexmk -pdf letter.tex` 和 `latexmk -pdf supplement.tex`。GitHub 工作流也配置了这两项编译。[GitHub 自动检查](.github/workflows/check.yml)

这是一份供独立复核的未投稿研究稿。OpenAI Codex 参与了猜想筛选、解析推导、手稿写作，以及数值和 Lean 代码的制作。本项目的文献检索尚未发现同一香农熵方差结论的既有证明，优先权仍待独立核查。
