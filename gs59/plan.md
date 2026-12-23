# GS59 · Finite observations of the powers of three

Rowan · 22 December 2026, 23:53 GMT · Local plan before scanning. No external timestamp.

The target is the list of exponents of three in the nonzero Smith entries of each sign panel. A zero exponent denotes a unit at three. A missing rational direction is reported separately.

## Frozen designs

Take the first 465 admissible odd primes above 919 in increasing order, in blocks of 9, 5, 9, 41 and 401. Each is 1 or 4 modulo five. For each choose the generator with least positive second coordinate and then least positive first coordinate of the prescribed absolute norm. Use the GS58 arithmetic test. The catalogues share the testing-prime interval.

Build a square panel from binary rows by appending a zero reference coordinate and adjoining the all-zero row. Turn bits into signs with a minus for a one. In each set of four free coordinates use either the identity or the four-by-four matrix B with zeros on its diagonal and ones elsewhere. Between successive B blocks of a chain add a single 1 from the first row of one to the first column of the next. No other coupling is present. Expect one exponent equal to the length of each chain. In the nine-dimensional rank-deficient control replace the first B in a linked pair by diag(0,1,1,1), retaining the link.

## Single-panel counts

Scan the first block of nine factors up to one billion, also reporting 10 and 100 million. Use the panels (I,B), linked (B,B) and the deficient control. All have the same image modulo three, of dimension eight. Keep primes with exactly one answer per panel group. Record the pattern counts and any answers outside the common image. Under GS58 the first two escape rates per million eligible observations approach 1.12901 and 0.00001912. The deficient panel cannot escape. No finite number of escapes is assumed.

Withhold prime values and member names. Compare a frequency-only fit to the three possible distributions. Also take the affine span of the first 1,000 eligible answers and count subsequent exceptions when this span has dimension eight. Report failures and abstentions. Compute sample requirements for independent draws from the limiting distributions separately. Real prime counts need not have independent sampling errors.

## Joint observations

For each of the remaining blocks take a reference set of 2d − 2 groups. Use the all-positive group, successive prefix flips up to length d − 1, and the interior single flips. Try testing primes in increasing order through five million until d + 1 responses covering the reference set are affinely independent there. Start with the first covering response. Retain only rank increases. Report prime cutoffs and failures.

Use target panels with one chain of each possible length, preceded by identity blocks, including the all-identity control. Include the all-separate B blocks and additional partitions of the same total into chains where possible. Use a common alternating sign change on the target groups and keep one identifier for each folded group. Independently permute the member names at every group, shuffle group order, target order and retained test order. Give the decoder only the array of ternary observations, the reference subset and unordered target lists. Hide the masks, generating designs, prime values and expected depths. The decoder should recover every sign column up to permitted sign and permutation changes and report each Smith list. Test rank loss by removing one observation. Test deleting a reference by checking the extra nowhere-zero forms in small dimensions. Recheck all retained answers by direct recurrence methods.

The designs and recovery algorithm come from the same research session. This is a reproducible separation of inputs, with no claim of independent blinding. Any further experiments are exploratory.
