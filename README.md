# The Output-Sensitive Complexity of Intersecting Convex Polygons

Köksal Berkay Denktaş · [Preprint](paper/Denktas%20-%20The%20Output-Sensitive%20Complexity%20of%20Intersecting%20Convex%20Polygons.pdf) · [LaTeX](paper/paper.tex)

How much of each polygon must an algorithm inspect to list the corners of their common intersection? For a triangular output, logarithmically many vertex accesses per polygon suffice on average. When the intersection has as many corners as one input, even a randomized algorithm can be forced to read a linear fraction of the input.

The inputs are **m convex n-gons** in counterclockwise cyclic random-access arrays, without preprocessing. The output is the explicit intersection in cyclic order. For a positive-area intersection, let **h** count its genuine corners. The algorithm discovers h as it runs.

| Range | Matching bounds | Model |
| --- | --- | --- |
| 3 ≤ h ≤ n | Θ(mh log(1 + n/h)) | Exact expected time. The lower bound counts expected vertex-record probes with bounded error, even given a strict interior point. |
| n ≤ h ≤ mn | Θ(mn log(2 + h/n)) | Deterministic algebraic computation trees with explicit output. Correctness is required at all output sizes. |

The bounds agree at h = n. With a strict common interior point the small-output upper bound is deterministic. Finding one deterministically adds O(m log n log log n) using [Chan's convex programming algorithm](https://doi.org/10.1006/jagm.1997.0914). Empty, point and segment intersections are handled during initialization.

## Why the two ranges differ

[Mount's question in Section 42.4](https://www.csun.edu/~ctoth/Handbook/chap42.pdf#page=14) asks about constructing the common intersection. Polarity turns the problem into a convex hull of ordered chains. Each tangent search can start at the previous contact and move forward. For larger outputs, merging groups first reduces the number of chains searched at every step. The small-output lower bound hides a movable corner in each of many runs. The large-output argument counts components of geometric decision problems.

## Reproduce the checks

Run **./check.sh** from the root with a POSIX shell, [Lean 4.36.0](lean-toolchain) and Python 3.10+ with assertions enabled. Only Lean Init and Python's standard library are used. Set LEAN to a full executable path if needed. The script treats Lean warnings as errors and compares all eight axiom reports with [AXIOMS.txt](AXIOMS.txt).

- [Lean](formal/ConvexIntersectionChecks.lean) checks seven numerical examples and proves the cleared-denominator tangent inequality for integer data under explicit hypotheses.
- [Baseline tests](audit/verify.py) compare forward scanning to a sorted hull and test polarity, corner perturbations, separated regions and output lengths.
- [Search tests](audit/search.py) load the baseline suite, then check galloping tangent queries, grouped hulls, the two-list pruning brackets and small target polygons with rounded anchors. Some oracles scan arrays in full. Floating-point trigonometry seeds a few target polygons, whose properties are then checked with rational predicates.

These are checks of individual arguments. The complete algorithm, LP-type analysis and asymptotic upper and lower bounds are proved in the manuscript. The repository does not contain a production implementation or an end-to-end Lean formalization.

## Rebuild the paper

Use pdfLaTeX with TeX Live 2026, amsart, geometry, Latin Modern, amssymb, microtype and hyperref.

    cd paper
    export SOURCE_DATE_EPOCH=1798070400 FORCE_SOURCE_DATE=1
    pdflatex -halt-on-error -interaction=nonstopmode paper.tex
    pdflatex -halt-on-error -interaction=nonstopmode paper.tex
    cmp paper.pdf Denktas*.pdf

Binary equality assumes matching fonts, packages and engine. Cite the preprint using [CITATION.cff](CITATION.cff). The manuscript, code and proofs are licensed under [CC BY 4.0](LICENSE).
