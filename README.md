# Mutually unbiased bases minimize fluctuations of basis-averaged Shannon entropy

[中文说明](README.zh-CN.md)

For a single Haar-random pure state, compute the Shannon entropy in each of a fixed collection of orthonormal bases, then average those entropies. Which choice of bases gives the smallest variance across states? The Letter derives an exact variance difference and shows that the minimizers are precisely the pairwise mutually unbiased families whenever a family of the required size exists. The case of a complete family answers Conjecture 2 of Puchała *et al.* [Physical Review A **92**, 032109 (2015)](https://doi.org/10.1103/PhysRevA.92.032109).

| Paper | Read | Source |
| --- | --- | --- |
| Letter — Haar pure states, exact variance excess and equality conditions | [PDF](paper/letter.pdf) | [REVTeX](paper/letter.tex) |
| Supplemental Material — induced mixed states, Tsallis entropies and qubit calculations | [PDF](paper/supplement.pdf) | [REVTeX](paper/supplement.tex) |

**Research status.** This is an unsubmitted research manuscript for independent review. The derivation measures fluctuations over states using their exact Born probabilities. All logarithms are natural. OpenAI Codex identified the candidate conjecture, developed the derivations, drafted the text and prepared the numerical and formal checks.

## Reproduce the qubit calculation

Run from the repository root with Python 3. The script uses the standard library and directly integrates binary entropies over the Bloch sphere. [Quadrature source](scripts/verify_entropy.py)

```sh
python scripts/verify_entropy.py
```

| Measurement bases | Analytic variance (nats²) | Direct quadrature (nats²) |
| --- | ---: | ---: |
| Two mutually unbiased bases | 0.008879945520 | 0.008879945515 |
| Two bases with squared overlap 3/4 | 0.015303543054 | 0.015303543047 |
| Repeating one basis | 0.035021977717 | 0.035021977694 |
| Three Pauli bases | 0.000165934788 | 0.000165934787 |

The last column uses 384 polar nodes and 1536 azimuthal midpoints. For the Pauli triple the three measurements are applied to the same state before averaging their entropies.

For induced mixed qubits, integrate over the uniform Bloch ball. The second script compares the entropy variance for two axes of dot product 3/5 with the variance for orthogonal axes. It tests Tsallis orders 1/2 and 2 and the Shannon limit. The exact order-two gap is 9/3500. [Mixed-state check](scripts/verify_induced.py)

```sh
python scripts/verify_induced.py
```

In dimension five, the Letter predicts the same variance for the two inequivalent measurement triplets in Fig. 2 of Serino et al. Their sampled distributions have different lower tails. For the sum of entropies in bits the predicted variance is approximately 0.13362082557 bit². [Five-dimensional measurement study](https://doi.org/10.1103/v24q-sl6n)

## Check the formal result

Use Lean 4.30.0, selected by `lean-toolchain`. The proof imports the Lean standard library. With Elan installed, run from the repository root. [Lean source](lean/CheckedKernel.lean)

```sh
lean lean/CheckedKernel.lean
```

`ReciprocalJensen.affineOverlapJensen` proves the finite reciprocal-kernel inequality and its equality condition over a linearly ordered field. This is the convexity step for pure states. The Gaussian reduction, integrals, and entropy variance formulas have analytic proofs in the paper.

## Build the papers

The included PDFs are reading copies typeset from the TeX sources with a separate renderer. The commands below use native REVTeX to produce the journal-style output.

With TeX Live, REVTeX 4.2 and latexmk installed, run the following commands in `paper/`. Each source contains its bibliography.

```sh
latexmk -pdf -halt-on-error -interaction=nonstopmode letter.tex
latexmk -pdf -halt-on-error -interaction=nonstopmode supplement.tex
```

The [GitHub Actions workflow](.github/workflows/check.yml) runs the numerical and Lean checks, builds both papers and makes the compiled PDFs available as a workflow artifact when Actions is enabled.
