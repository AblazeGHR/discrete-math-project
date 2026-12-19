# How Much State Must Survive a Restart? · V3

[English report](report.pdf) · [Source](report.tex) · [Offline demo](demo.html) · [Verifier](verify_frontier.py) · [Validation](VALIDATION.md) · [Changes](CHANGELOG.md)

A CS201 discrete mathematics project by Haorong Guo.

Read seven binary cards until a label appears three times. Keep the winner and one bit. After turning the cards face down, can you tell whether the winner appears four times? The best bit about the stopping position needs three extra reads in the worst case. The parity of matches in the first three cards needs only two.

## Try the example

Download the HTML file and open it in a browser. It runs locally with no server, network or libraries. Select **Example**, then **Play** or **Start scan**. The example starts with 1101010. Compare the parity tasks using **Task** or choose a row of the comparison table.

- The reference starts after card 4 and reads cards 5 and 6.
- Parity with recovery reads cards 4, 5 and 6.
- Parity with direct verification needs only card 6. Change cards 4 and 5 to make 1100110. The stop moves to 5 and the same one-card answer works.

Click **Check all 128 rows** to see correctness, individual deadlines, mean cost and the distribution of excess reads for each strategy. A negative excess means fewer reads than the reference. The observer can see the input and query history. The verifier receives only the message and a function that tests one position for a match with the saved winner.

## Read the report

Pages 1–14 contain the problem, main arguments, conclusions and references. The general proofs and executable checks occupy pages 15–26. Section 5 follows the same four prefixes from a forbidden group at slack 1 to the odd parity class at slack 2. Section 6 compares stop and prefix codes. Section 7 separates the task of answering directly from recovering the position first.

| Extra bits | Minimum slack | Best direct mean | Best recovery mean |
| ---: | ---: | ---: | ---: |
| 0 | 4 | 77/16 | 83/16 |
| 1 | 2 | 87/32 | 47/16 |
| 2 | 0 | 27/16 | 27/16 |

These means assume independent fair cards and enforce the listed slack on every input. If the bit is fixed to parity, recovery averages 3. The L/R bit moves the normalized prefix 01101 into the odd class. Both tasks attain their optima with this bit.

## Reproduce

Open this directory in a terminal and run the two commands below with a full TeX distribution. Then run [verify_frontier.py](verify_frontier.py) with your Python 3.10 or later interpreter. The verifier uses the standard library. Keep assertions enabled.

```sh
pdflatex -halt-on-error report.tex
pdflatex -halt-on-error report.tex
```

The separate listings in Appendix E also run together without the companion files. Their output is recorded in [VALIDATION.md](VALIDATION.md).

## Research background

The question grew out of the author's unpublished research on the Theory of Knowledge Computation (TKC). Page 1 distinguishes the earlier model and results from the discrete mathematics analysis. The report includes the definitions and proofs needed to read it independently.
