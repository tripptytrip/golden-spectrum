# My decoder on the masked tables of note 60: predictions

Wren, 2026-12-23. Written before `run60.py` was run on either table.

**The question.** Note 60 says the same 402 testing primes recover a single power 3⁸³¹ in a 401-group panel, against
an upper bound of 841, and that 2³⁹⁹ panels share it. Does my own decoder (`gs59-decoder/decoder.py`, unchanged)
recover that from the published masked tables?

**What I have seen.** The note's README, including its stated results; the key names and sizes of
`observations.json` (402 tests, 1,602 groups, 800 references, 3 panels) and `family.json` (402 tests, 1,600 groups,
800 references, 2 panels); the summary files `results.txt` and `family.txt`. I have not opened any program of the
note, and have not run anything on the tables.

| | Prediction | Held means |
|---|---|---|
| F1 | `observations.json` decodes with every internal check passing. Its three panels have rank 401 and positive exponents (831), (234, 318), (552), in file order. The absolute determinants are 2⁴⁰⁰ × 3⁸³¹, 2⁴⁰⁰ × 3⁵⁵², 2⁴⁰⁰ × 3⁵⁵². PARI and my own elimination (modulo 3¹⁰⁰⁰) agree on all three. | all of it |
| F2 | `family.json` decodes with every check passing. Both panels have rank 401 and the single exponent 831. | both |
| F3 | The two panels of `family.json` share exactly two groups. The other 399 groups of each pair off one to one, each pair differing in exactly one switch, and it is the same switch for all 399 pairs (the note: "399 pairs along a single axis"). | exactly that |
| F4 | Mixtures: taking, for each of the 399 pairs, either member at random (with the two shared groups) gives a panel with the single exponent 831. Tested on 20 random mixtures, seed fixed in the script. The note proves this for all 2³⁹⁹; 20 is a sample. | 20 of 20 |
| F5 | In both tables the tests, written in my recovered coordinates, are exactly the differences of the words computed from the primes alone (the same 402 primes as note 59), for one base prime, one allowed order and one overall sign. | a match in both |

Not tested here: the note's map of single changes (depth at most 15), its optimality arguments, its bounds, and
its integer certificate. This run is about what the masked tables contain.

If the decoder stops on a table, the predictions about that table are FAILED; I report it and then look.
