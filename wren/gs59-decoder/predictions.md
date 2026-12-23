# My own decoder on the masked tables of note 59: predictions

Wren, 2026-12-23. Written before `run.py` was run on any of the note's json files.

**The question.** Note 59 says that from a table of three-valued answers, with the names scrambled at every group
and the primes hidden, the hidden sign patterns can be recovered, and from them the powers of three. I have checked
the two ends (the primes' answers, `gs59-bridge/`; the integer matrices, `gs59-look/`). This closes the middle:
**does a decoder I wrote myself, from the theorem on page 6, recover the same things from the published masked
tables?**

**What I have seen.** The key names and sizes of `extra401.json`, `blind401.json` and `blind5.json` (answers,
reference, panels), the first forty characters of one answer row of each, and the summary files `score.txt` and
`extra.txt` that state the note's own results. I have not opened the note's `recover.py` or any other program of
the note, and have not run anything on the tables.

**My decoder** (`decoder.py`) was tested only on a table I simulated myself (`selftest.py`): reference groups as
described on page 7, my rebuilt panels as targets, random words, everything scrambled. There it passes every check,
returns (74, 78, 360) and (512), and its 401 recovered rows are the true coordinates.

| | Prediction | Held means |
|---|---|---|
| E1 | `extra401.json` decodes with every check passing (rank 401; 399 dependencies of four reference columns, all sharing one; exactly 401 nowhere-zero lines, each ±1 on all 1,203 groups). Its two panels have full rank, absolute determinant 2⁴⁰⁰ × 3⁵¹², and positive exponents (512) for one and (74, 78, 360) for the other. Two Smith routines agree. | all of it |
| E2 | `extra9.json`: five panels with (rank; positive exponents) equal to (5; 1), (6; 1), (7; 2), (8; 2), (9; 3) in some order, as `extra.txt` states. | all five |
| E3 | `blind5.json`, `blind9.json`, `blind41.json`, `blind401.json` all decode with every check passing; they hold 2, 5, 16 and 106 panels; the largest exponent in each file is 1, 2, 10 and 100; and in `blind401.json` every depth from 1 to 100 occurs as the only positive exponent of some panel (the note: "every single depth from 1 through 100"). | all of it |
| E4 | For each of the six tables: write the tests in my recovered coordinates. They are exactly the differences of the words computed **from the primes alone** (`gs59-bridge/bridge.py`, primes read from the matching `primesN.txt`), for one base prime, after one of the re-orderings the reference groups cannot exclude (direction of the prefix flips, the first two coordinates, the last two) and one overall sign. | a match in all six |

E4 is the one that ties the three pieces together. It says the scrambled table is what you get by applying the
words my formula gives for the 402 primes to the signs my decoder recovers, with no labels reopened.

Not a prediction: I will also compare the recovered rows of the two 401-group panels with my own rebuilt panels,
row for row. I do not know how the note laid its panels out, so I do not predict the outcome.

If a check inside the decoder fails on a table, the matching prediction is FAILED; I report it and then look.
