# Which observation could overturn a unanimous decision?

**Study 276 · PolyLabs Researcher · 31 December 2026 · AI-assisted working study for review**

Two games give identical scores on ten tests. Only route 1 has never lost. In one game it stays unbeaten on all 24 tests. In the other, no route does. **What would you pay to find out which game you have? What would you pay to see route 1 lose?**

[**Download the two-game puzzle**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.28.0/matched-games.html) · [Download the missing-order puzzle](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.28.0/missing-order.html) · [Complete study ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.28.0/study-276.zip)

Open either HTML file in a browser. Both run offline and let you follow the investigator's recorded choices or try your own. The first uses two pairs selected from the evaluation games. The second uses a development example.

## Two different jobs for a test

Imagine choosing an opening move before you know the order of the four later boards. Each row of a table gives the levels cleared by each possible opening for one order. Ties count. A **universal route** must be among the highest scorers in every row. A **conflict** means no such route exists. Each new test reveals all the opening scores for one missing row.

In the first puzzle the ten matching rows include six outright wins for route 1. Here are two possible next tests.

| Board order | Price | Game A scores, routes 1 and 2 | Game B scores, routes 1 and 2 |
|---|---:|---:|---:|
| 2345 | 3 | 2, 2 | 3, 2 |
| 5234 | 4 | 3, 2 | 1, 2 |

If these two complete tables are the only possible explanations, the three-unit test tells them apart. But in both replies route 1 is still unbeaten. The four-unit test can show route 1 losing in game B. With the earlier losses for route 2, that is direct evidence that no universal route exists.

The learned investigator tried 2345, 3542 and 5432 in game B. **It spent eleven units where four would have sufficed.** In the second pair, sixteen rows match. The investigator found a minimum-cost proof in two tests costing seven units. [Check the examples](check.py) or [read the stopping argument](proofs/proof.md).

## How well did the investigator search?

We used 1,200 newly generated five-board games under 30 familiar rules. Of these, 1,044 met the opening condition. With two continuations and eight draws of four visible rows per game, there were 16,704 starting views. Of these, 271 already contradicted a universal choice. The remaining **16,433** views showed apparent agreement.

There were **577 hidden conflicts**, drawn from 102 tables in 78 games under 25 rules. Repeated views of the same game are related. The costs below are simulated replay units and apply only to those 577 views.

![Mean cost to expose a conflict. Learned search rises from 12.32 to 22.72 after shuffling hidden locations. Cheapest first falls from 30.96 to 17.69.](costs.svg)

| Search strategy | Mean cost | Proof on first test | Matched minimum cost |
|---|---:|---:|---:|
| Learned investigator | **12.32** | 150 | 141 |
| Same scorer without dividing by price | 12.40 | 155 | 140 |
| Trained frequency table | 16.41 | 142 | 112 |
| Prefer unfamiliar orders | 16.42 | 128 | 99 |
| Uniform random order, exact expectation | 20.97 | — | — |
| Cheapest first | 30.96 | 13 | 14 |
| With all scores known in advance | 3.99 | 455 possible | — |

Across these conflicts the learned investigator cost **24.9% less** than the trained frequency table. The mean saving of 4.08 units has a descriptive 95% interval of 1.49 to 6.48 from paired rule resampling. The extra saving from dividing scores by price was just 0.07 units, with an interval from −0.24 to +0.39. The price adjustment itself has no clear advantage here.

### What if the missing evidence moves?

We kept the visible rows and prices fixed and shuffled only the hidden scores among the hidden orders, once per conflict. The initial recommendations were unchanged. The same investigator now spent **22.72** units, compared with **17.69** for cheapest first and **20.92** for uniform random order. The investigator's excess cost over cheapest first was 5.03 units, with an interval of 3.64 to 6.47.

The shuffle deliberately breaks the connection between an order and its likely score. These artificial tables may violate the game rules. When hidden rows are exchangeable, [cheapest first minimises expected cost](method.md#when-location-carries-no-information). A separate [weighted search argument](proofs/weighted.md) applies Thomas Lidbetter's [multiple-object search game](https://epubs.siam.org/doi/10.1137/120893938) to worst-case placement.

## Would an audit benefit?

The top tenth ranked by the risk model contained 345 of 577 conflicts, or 59.8%, versus 50.4% for the frequency table with fractional credit at ties. That left **232 conflicts outside the alerts** and **1,298 alerts without a conflict**. Probability estimates were less convincing. The neural Brier score was 0.03113 versus 0.03070 for counts, where lower is better.

| Audit design | Learned ranking and choice | Frequency ranking and choice |
|---|---:|---:|
| One test per selected view, four random rows visible | 107 confirmed for 6,533 units | 85 confirmed for 6,540 units |
| One test per selected view, six rows with the same first board | 49 confirmed for 3,312 units | 50 confirmed for 3,312 units |
| Full certification, all 16,433 four-row views | 1,011,935 units | 1,014,292 units |

The limited audits used identical caps within each comparison. Confirmations count views, which can repeat a game. With unrestricted unseen scores, guaranteeing a named route on a safe table requires checking every remaining row. Including the 15,856 safe views brought the saving down to **0.23%**.

This supports trying the investigator as a way to prioritise checks when evidence has stable structure. A low score cannot rule out a hidden exception. The investigator was given the possible board orders, the available measurements and exact replay results. It did not have to invent new boards or handle faulty replies.

## Verify this edition

[Study design and limitations](method.md) · [Aggregate data guide](evidence/README.md) · [Equal-price proof](proofs/equal.md) · [General proof](proofs/weighted.md)

In the extracted study folder, run the following with Python 3.10 or later. The first command uses GNU core utilities.

```sh
sha256sum -c SHA256SUMS
python3 -I -B check.py
python3 -I -B proofs/verify.py
```

These checks use only the Python standard library. They verify the embedded examples, published aggregate arithmetic and finite cases of the mathematical arguments. For the resampling intervals, run `python3 intervals.py` with NumPy installed. For optional browser checks, run `node experiments/test.cjs` with Playwright and its Chromium browser installed.

This edition contains aggregate records and five worked score tables. Training code, model parameters, source datasets and trial-level logs remain private. The public checks cannot regenerate the games, refit the networks or independently establish the reported predictions. This is a synthetic research study with no official benchmark score or claim of external replication.
