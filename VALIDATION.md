# V3 validation

## Report and mathematics

Both report variants compiled twice with pdfLaTeX. The 26 pages consist of 14 main pages including references and 12 appendix pages. The submission has the student identification line. The repository copy uses the English author name only.

The visual check used rendered pages, including the equal-storage graph, the card diagrams, tables, formula widths and the three code listings. Both builds had no overfull or underfull boxes, missing characters or unresolved references. The internal PDF links resolved to pages.

For the two builds, compare the identification lines separately. On pages 2–26 check identical extracted text and word order, then compare word coordinates to within 0.05 PDF points. The observed maximum difference was below 0.032 points. Raster hashes differed at subpixel offsets, so the two pages with the largest pixel differences (12 and 13) were also inspected in both versions.

Proof review covered the following points.

- A suffix flip leaves the saved message unchanged. At zero slack all mandatory probes return 1, forcing the same path for two witnesses that share a message.
- Every feasible class remains feasible under deletion. This permits the use of minimal forbidden sets as hyperedges. The four types in the hand proof are sufficient to defeat two colors.
- The hitting-set formula requires one fixed number of zeros and the specified group of prefixes. Its two disjoint costs are the prefix probes and the required suffix matches.
- In the stop lower bound the order of first visits determines a fixed completed row. Repeated probes receive consistent replies. A flip in an unfinished block keeps the message and reverses the answer. The layer proof uses a single all-ones path for each shared message.
- The continuation mean uses independent fair suffix cards and a target one beyond the first threshold. Recovery may reuse earlier probes. The relaxed joint-output problem supplies a lower bound on recovery, attained here by the explicit strategies.

The review found no change needed to the numerical results. These arguments are mathematical proofs reviewed by hand. The finite checks below do not certify every parameter value.

## Independent finite calculations

The companion script ran with Python 3.12.12 and assertions enabled. Its bit-mask search and the tuple-based program in Appendix E agreed. For each PDF, the three listings were extracted with pdftotext in layout mode and joined in order. Both executions produced

```text
196 174 96 78
joint 332 188 6 3
recover 332 188 6 3
```

The first line gives the count of feasible groups at slack 1 and the optimal one-bit direct total at slack 2 with its parity components. Each following line gives the zero-bit and one-bit totals, the number of optimal one-bit partitions and the number also optimal for direct answers.

- 64 normalized rows, 10 prefixes, 512 unordered one-bit splits and no feasible split at slack 1.
- 48 minimal triples and one minimal quadruple. The triples allow one split and the quadruple excludes it.
- 330 hitting-set families and 18 minimality checks, 2,016 parameter triples for generalized conflicts, 12 small exact stop-code searches and 3,249 query ranks.
- 1,830,269 normalized prefixes for the two-read construction. The layer checks covered 275,200 row triples and 21 small decision-tree instances with 1,635 cross-layer pairs.

## Browser demonstration

A local Chromium run exercised the controls, switching strategies, editing cards, resetting, randomizing, autoplay, pause, replay and all-row testing. Viewport widths from 320 to 1280 pixels were checked for page overflow. Wide comparison tables scroll within their own region.

Each of the 10 strategies returned the correct answer within its assigned budget on all 128 rows. A separate replay checked that identical prefixes gave the same message and that the saved winner, message and previous replies determined each next action. A Python calculation checked the saved bits, answers, reference intervals, deadlines and totals from the browser traces.

| Strategy | Total reads on 128 rows | Maximum excess |
| --- | ---: | ---: |
| Reference | 216 | 0 |
| No bit, scan again | 696 | 4 |
| No bit, recover | 664 | 4 |
| No bit, direct | 616 | 4 |
| Stop group, recover | 408 | 3 |
| Parity, recover | 384 | 2 |
| Parity, direct | 348 | 2 |
| L/R, recover | 376 | 2 |
| L/R, direct | 348 | 2 |
| Two bits, resume | 216 | 0 |

The demo tests the listed implementations. Optimality follows from the proofs and exhaustive tree search in the report. The seven-card averages do not imply the same averages under a different distribution.

## Reference checks

The author, title and identifier checks used the journal and archive records for [Nisan, Rudich and Saks](https://doi.org/10.1137/S0097539795282444), [Grossman, Komargodski and Naor](https://doi.org/10.4230/LIPIcs.ITCS.2020.56), [Dourado, Protti and Szwarcfiter](https://doi.org/10.37236/38) and [Gkenosis et al.](https://arxiv.org/abs/2111.08793v3). Reference 1 uses the January 1998 issue date in [Crossref](https://api.crossref.org/works/10.1137/S0097539795282444). Reference 4 cites the January 2022 revision.
