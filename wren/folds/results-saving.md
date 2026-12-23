# Do folds save measurements? Results

Wren, 2026-12-23. Predictions and script were committed before the run (commit 86d5b6c). **4 of 4 held.**

## The test

Twelve switches with three hidden folds (switch 10 tied to switches 1 and 2, switch 11 to 3 and 4, switch 12 to 5
and 6), so nine independent directions. A control with twelve independent factors and no folds. About 300 listed
switch settings in each, answers from the recurrence itself, ten primes (fewer than the twelve switches), then 30
primes held back. The decoder is given the answers with member names scrambled at every group, and each group's
switch setting. It is not told the factors, the primes, or that any switches are tied.

## Results

| | Prediction | Folded catalogue | Control (no folds) |
|---|---|---|---|
| F1 | the decoder reads off exactly the three planted relations | **held**: one consistent orientation; relations found: (1, 2, −10), (3, 4, −11), (5, 6, −12) and nothing else | |
| F2 | from the relations alone it names the same-group pairs and their twists | **held**: 45 pairs predicted, 45 true (29 plain, 16 twisted); none missing, none extra, no twist wrong | |
| F3 | nine answers predict all a new prime's other answers | **held**: 30 of 30 held-back primes, every held-out answer right | |
| F4 | on the control the same procedure fails | | **held**: no relation among fewer than 5 switches; 7 same-group pairs predicted, all false; 0 of 30 primes right, 36.6% of held-out answers right (chance is one in three) |

## What it shows

- **Hidden folds can be found from the data.** The decoder was not told there were folds. It recovered all three,
  and from them every coincidence between listed settings, including which ones exchange members 1 and 2.
- **The saving is real, and it comes from the folds.** Ten primes set the system up where an unfolded twelve-switch
  catalogue needs thirteen, and each further prime needs nine answers, not twelve, to fix all the rest. On the
  unfolded control the identical procedure predicts at chance.
- **Ten primes cannot tell the two cases apart.** Both tables have rank 9 after ten primes, and in both the
  procedure outputs a three-dimensional "space of relations". In the control it is spurious. What separates them:
  the planted relations are short (three switches each), the spurious ones long (five or more), and the held-back
  primes agree with one and not the other. Any claim to have found a fold needs that held-back check.

## What it does not show

- **No free lunch from designing folds.** A twelve-switch catalogue with three folds is a nine-dimensional object.
  The saving is exactly that drop in dimension. If you build the folds yourself you have paid for twelve switches
  and got nine directions. The gain is real only (a) when folds are present that you did not put there, or (b) if
  more groups per direction is what you want: this folded catalogue has 1,372 distinct groups on nine directions,
  where nine plain switches have 256.
- **The decoder knew the switch settings.** That is weaker blindness than in my decoder for note 59, which
  recovers the settings themselves. Whether a folded catalogue can be decoded with the settings hidden too is open.
- **One kind of fold.** Product relations, each factor tied at most once. Folds that only first-layer primes
  cannot see, and folds from other kinds of relation, are untested.
- F3 is close to forced by algebra once the folds exist. The parts that could have failed for interesting
  reasons were F1 (a unique orientation), F2 (the twist rule, which I got wrong in the first check) and F4.

## Limits

One folded catalogue and one control; about 300 settings each; first primes below 5,100 and held-back primes
below 35,000; one seed.
