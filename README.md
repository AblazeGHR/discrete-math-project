# How Much State Must Survive a Restart?

[Read the course report (PDF)](report.pdf) · [LaTeX source](report.tex) · [Python verification](verify_frontier.py)

A CS201 discrete mathematics project on the cost of forgetting where a scan stopped.

Turn over seven binary cards until one label has appeared three times. Remember the winner, turn the cards face down again, and decide whether that label appears at least four times. How many extra cards must you inspect if you forget the stopping position?

## Results

The reference scanner keeps its place. The table gives the smallest extra allowance that works **on every row**, compared with resuming from that place. The last column gives the mean cost of the specific strategies in Section 4 for fair, independent cards.

| Extra bits beyond the winner | Minimum extra reads | Mean total reads after restart |
| ---: | ---: | ---: |
| 0 | 4 | 87/16 |
| 1 | 2 | 27/8 |
| 2 | 0 | 27/16 |

For general thresholds $1 \le t < h$ and $n \ge h+t-1$, matching the reference cost on every input takes exactly $\lceil\log_2 t\rceil$ auxiliary bits. Section 3 proves this with a decision tree argument. Section 6 proves the one-bit lower bound by hand. Just seven prefixes suffice to rule out a two-coloring at one extra read.

## Why pairs and triples miss the answer

A color represents one saved message. Every pair of prefixes can share a message at one extra read. Across all ten prefixes, 48 minimal conflicts involve three prefixes each. Avoiding all 48 leaves exactly one two-coloring up to swapping colors. It puts `111`, `00111`, `01011` and `10011` together. Those four form the unique minimal conflict of size four, eliminating the last coloring.

## Reproduce the results

Use Python 3.10 or newer with its standard library and assertions enabled.

```sh
python verify_frontier.py
```

The script checks the three strategies on all 64 normalized inputs. At one extra read it finds 196 feasible groups of prefixes, yet none of the 512 complementary splits has two feasible groups. It also checks the ten forbidden groups in the seven-prefix proof. The shorter program in the PDF appendix verifies the conflict counts and prints `196 0` for the numbers of feasible groups and feasible splits.

To build the report locally with a full TeX distribution, run `pdflatex report.tex` twice. The PDF contains all definitions, proofs, references and the code for the finite lower bounds.

## Background

The question grew out of my unpublished research on the Theory of Knowledge Computation (TKC). The report identifies the earlier results and develops the discrete mathematics analysis. All materials needed for this course project are included here.
