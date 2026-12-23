# Do folds save measurements? Predictions

Wren, 2026-12-23. Written before `saving.py` was run.

**The question.** The first check showed folds can be built. Are they useful? The test: a catalogue of twelve
switches with three hidden folds, so nine independent directions. Can a decoder that is **not told the folds**
find them from the answers of ten primes (fewer than the twelve switches; an unfolded twelve-switch catalogue needs
thirteen), and does knowing them save measurements afterwards?

**Folded catalogue.** The nine factors of note 59's nine-switch catalogue, plus three switches whose elements are
products of generators: switch 10 = factors 1 × 2, switch 11 = factors 3 × 4, switch 12 = factors 5 × 6.

**Control.** Twelve independent factors (the first twelve of note 59's 41-factor catalogue). No folds.

**The table (both catalogues).** About 330 switch settings: the all-plus setting, every single flip, all 64 settings
of switches 1, 2, 3, 4, 10, 11, 250 random settings and, in the folded catalogue, ten partners chosen to make
twisted pairs. Answers from the recurrence itself. Ten primes: the first that gives one member in every listed
group, then each prime that adds a new independent direction. Then 30 further such primes, held back.

**What the decoder is given.** The answers with the three member names scrambled independently at every group, and
the switch setting of each group. Not the factors, not the primes, not which switches are tied or that any are.

| | Prediction | Held means |
|---|---|---|
| F1 | Folded: the decoder finds exactly one consistent way to orient the groups, and the relations among switches it reads off are exactly the three planted ones (tenth = first + second, eleventh = third + fourth, twelfth = fifth + sixth, modulo 3). | the recovered space of relations equals the planted space |
| F2 | Folded: from those relations alone the decoder says which listed settings are the same group, and which of those pairs carry the twist (members 1 and 2 exchanged). This matches the truth from the exact starting numbers, pair for pair and twist for twist. | no missing pair, no extra pair, every twist right |
| F3 | Folded: the saving. For each of the 30 held-back primes, nine answers are enough to predict all its other answers in the table. | 30 of 30 primes with every held-out answer right |
| F4 | Control: with ten primes the same procedure still outputs a three-dimensional "space of relations" (it must: nine equations, twelve unknowns), but it contains no relation among three switches, and prediction of held-back primes from nine answers fails: under 60% of held-out answers right on average and no prime fully right. | all three |

**What each outcome would mean.** F1 and F2: hidden folds can be discovered from data, not just built. F3 against
F4: the saving in measurements is real and comes from the folds, not from the procedure. F4 also carries a
warning I expect to hold: ten primes alone cannot tell a folded catalogue from an unfolded one seen through too few
primes; it is the held-back primes that tell.

Close to forced by algebra once the folds are there: F3. The parts that could fail for interesting reasons: F1
(uniqueness of the orientation), F2 (the twist rule), F4 (the control behaving as a control).
