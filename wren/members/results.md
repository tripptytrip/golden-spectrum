# Why three members? Two, three and five compared. Results

Wren, 2026-12-23. Predictions and script were committed before the run (commit 650ab2d). **6 of 6 held**, and the
outcome goes against what I had told Michael in chat.

## The question

Every group in the model has three sequences ("members"), and all the powers of three come from that. Is three
forced? I had said, before doing any working, that three may be the smallest number that works, because +1 and −1
are the same modulo 2. I then worked the two-member case through and the algebra disagreed with me. The test put
the two against each other: catalogues with two, three and five members, five factors, all 16 groups, every split
prime below 80,000, answers from the recurrence itself.

## Results

| | Prediction | Outcome |
|---|---|---|
| M3 | control: the general code reproduces the known three-member behaviour | **held**: 837 of 837 covering primes have answers w·s modulo 3, and the word equals the one from `gs59-bridge` for all 837 |
| M2a | with two members there are primes whose chosen member changes with the switches | **held**: 46 of the 394 covering primes. **My chat claim was wrong.** |
| M2b | two members: φ a non-square gives the same member in every group; whenever the member changes, φ is a square | **held**: 345 of 345, and 46 of 46 |
| M2c | two members: answers are c + Σ w_i·x_i modulo 2 (x_i = 1 when switch i is off), with w computed from the prime alone | **held**: 394 of 394, and 394 of 394 |
| M5a | with five members the chosen member changes with the switches and the answers are w·s modulo 5 | **held**: 41 primes change; 877 of 877 covering primes of the predicted form |
| M5b | five members: the word from the prime alone equals the word read off the recurrence | **held**: 877 of 877 |

| members | covering primes | member the same in every group (first layer) | member changes with the switches (next layer) |
|---|---|---|---|
| 2 | 394 | 348 | 46 |
| 3 | 837 | 742 | 95 |
| 5 | 877 | 836 | 41 |

With five members all five occur: the prime 3,251 picks members 3, 0, 4, 1, 4, 1, 0, 2, 4, 1, 0, 2, 0, 2, 1, 3 in
the sixteen groups.

## What it shows

- **Three is not forced.** The model works with two members and with five in exactly the same way as with three:
  primes at the first layer pick the same member everywhere, primes at the next layer pick a member that depends
  on the switches, by a rule that can be computed from the prime alone.
- **Where my argument went wrong.** I treated the answer as a sum of signs taken modulo the number of members. For
  two members that sum is read modulo 4, not 2, and +1 and −1 differ there. Put in terms of on/off bits, not signs,
  the rule is the same for every number of members: answer = constant + Σ w_i·x_i.
- **So the powers of three are the three members seen through the matrices.** With L members the primes would
  read the same panels modulo L. Nothing on the prime side singles out three.

## A look, not a prediction: how much each choice yields

Counting only primes whose answers depend on the switches, and weighting each answer by the information it carries
(1, 1.58 and 2.32 bits for 2, 3 and 5 members), per split prime scanned:

| members | informative primes of 3,898 | bits per answer | bits per prime scanned |
|---|---|---|---|
| 2 | 46 | 1.00 | 0.012 |
| 3 | 95 | 1.58 | 0.039 |
| 5 | 41 | 2.32 | 0.024 |

In this one catalogue and range, three gives the most per prime scanned: more members carry more per answer but
informative primes become rarer (they need 25 to divide p − 1 for five members, 9 for three). That would be a reason
to *choose* three. It is one catalogue, one range and a rough measure; I would not lean on it without a proper test.

## Limits

- One five-factor catalogue, primes below 80,000, member counts 2, 3 and 5 only.
- A slip in my own harness: its first cross-check line reported that the fast method and the term-by-term
  recurrence agreed in only 49 of 75 cases. The comparison was sensitive to the order in which members were
  listed. Redone as sets (`look_check.py`): 180 of 180 agree, including all 41 covering cases. The predictions
  only use covering primes, where one member is listed, so they were not affected.
- The two-member and five-member rules are derived here by the same reduction as note 57, page 3; I have not
  checked them against anyone else's work.
