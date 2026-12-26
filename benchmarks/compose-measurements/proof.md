# How 44 short tests certify every chain length

[Main experiment](README.md) · [The 44 tests](data/certificate.csv) · [Formal proof](lean/Certificate.lean) · [Network width](lean/Width.lean)

## The claim

A machine has exactly three possible messages. Write **+** for the same direction, **−** for the opposite direction, and **0** for no usable evidence. Each experiment resets the machine to +, supplies any finite sequence of inputs and reads only the last state. The update is deterministic and the same at every step. There is no extra hidden memory or clock.

One input is a record of four comparisons. There are sixteen possible records.

* A means four agreements. It should leave the message unchanged.
* B means four disagreements. It should swap + and − and keep 0 unchanged.
* Each of the fourteen mixed records C should send every message to 0.

**The minimum number of endpoint experiments required to certify that rule on every finite sequence is 44.** Test length is unrestricted and each whole sequence counts once. The same minimum applies to the quantised neural model with any width of at least seven. These are black-box tests of deterministic outputs. Knowing the weights permits a different verification method. Noisy physical experiments do not satisfy this protocol automatically.

## Why 44 suffice

Run these tests from left to right. Each C in the last three rows stands for one particular mixed record. Repeat those rows separately for all fourteen choices.

| Sequence | Required final message | Number of tests |
|---|---|---:|
| B B B A B | + | 1 |
| A B A B A B | − | 1 |
| C A B | 0 | 14 |
| B C | 0 | 14 |
| C C | 0 | 14 |

Here is the useful constraint. The first three rows all end with the same two operations, A followed by B. Call that combined operation P. Its outputs include all three states, so P is a permutation. On a set of three elements both A and B must therefore also be permutations.

The second row says that applying P three times sends + to −. Cubing a permutation of three elements either gives the identity or leaves a swap unchanged. Hence P swaps + with − and fixes 0.

The first row says P sends the result of three Bs to +. The input to P must therefore have been −. So B cubed sends + to −. The same argument gives B equal to the swap. A must be the identity.

Now C A B gives 0, and P fixes 0. This forces C applied to + to give 0. The test B C forces C applied to − to give 0. The test C C forces C applied to 0 to give 0. This determines the entire transition table. Reusing it proves the claim at every length.

## Why 43 cannot suffice

Separate all possible questions by the **last mixed record** they contain. Put the questions with no mixed record in their own group.

First consider two rivals. On a nonempty sequence made only of As and Bs one always returns + and the other always returns −. Upon a mixed record both erase their message permanently. All sequences containing a mixed record agree with the desired rule. A single pure question cannot exclude both rivals, so at least two pure questions are needed.

Next fix one mixed record C. Consider five machines that agree with the rule except at **one** entry in the C column. Change its normal output of zero as follows.

| Incoming state at C | Alternative outputs | Number of rivals |
|---|---|---:|
| + | + or − | 2 |
| − | + or − | 2 |
| 0 | + | 1 |

A word whose last mixed record is different from C eliminates none of these rivals. That last mixed record resets them all. Nor can a pure word eliminate any.

**A question ending its mixed records with C eliminates at most two of the five.** To see this, consider the first mixed record in the word.

* If it is another record, the four rivals changing a live state enter 0 and stay there. Only the last rival could be detected.
* If it is C, the incoming state is + or −. Only the two rivals for that incoming state can diverge at this point. They give opposite live answers. The fifth rival is still at 0.
* If there is no further mixed record, at most those two differ. If another mixed record occurs, the two differing states are still opposites just before it. At least one must be erased, since each rival changes only the same incoming row of C. Once erased it stays erased. At most one of those two and the fifth rival can differ at the end.

Excluding five rivals at a rate of at most two per question requires at least three questions in this group. There are fourteen disjoint groups plus the pure group. The lower bound is **2 + 14 × 3 = 44**.

This also covers deterministic adaptive testing. Follow the branch on which the intended machine answers every question. If fewer than 44 questions are asked, a rival gives the same transcript throughout. It must therefore receive the same verdict.

The same counting proof works for m distinct erasing inputs, m ≥ 1, with one identity input and one swap input. The answer is 2 + 3m. For k binary comparisons per input with k ≥ 2 it becomes 3 × 2ᵏ − 4. The Lean files check the four-comparison case.

## Do the rivals fit inside the network?

Yes. Encode the message s as −1, 0 or +1 and the four observations x as signs. For a particular sign record v and a live state u define

    D(u,v) = max(0, u s + v·x − 4).

This is one ReLU. It returns one exactly when the input is (u,v), and zero otherwise. A wrong bit reduces the dot product by two. A zero incoming state reduces the first term to zero.

Four units implement the intended rule directly

    D(+,A) − D(−,A) − D(+,B) + D(−,B).

Changing the four output coefficients to all +1 or all −1 implements the two pure rivals. A live-state fault at C costs one extra unit. A zero-state fault costs three extra units using

    max(0, C·x − 3) − D(+,C) − D(−,C).

Every rival thus uses at most seven units. Integer weights can be represented exactly at the trained precision. Additional units can have zero output weight. This establishes the lower bound inside the neural architecture. It does not assert that seven is the smallest possible width. The four-unit formula was derived after fitting. The trained network has 24 hidden units.

## What the weights and graph imply

The [exported network](lean/Weights.lean) uses signed integers for all 169 parameters. Its numerator is divided by 1,000,000 before rounding at ±0.5. The least distance of a numerator to either cutoff, over all 48 inputs, is 401,229 for the selected model. [Integer checks](data/transitions.csv) reproduce the table, and Lean proves the resulting function equals the rule above. The output for any chain is the product of its local signs, including a zero for every mixed input.

For a graph assume that a sign p(v) can be assigned to each vertex, with the target at +. Every informative edge from u to v must transform p(u) into p(v). For an undirected graph this amounts to a positive sign product around every informative cycle. The mixed edges send zero.

Initialise every other vertex to 0. At each synchronous step add its incoming messages to its existing state, then clip to −1, 0 or +1. **After r steps a vertex carries p(v) exactly when it can be reached in at most r informative edges.** Otherwise it carries 0. Induct on r. Every nonzero contribution has the same sign, so they cannot cancel. A contribution exists precisely when a vertex was reached already or a reached predecessor supplies an informative edge. This also explains why the first time a signal can reach the final layer of the test graph requires only one forward pass.

[Graph.lean](lean/Graph.lean) verifies the induction, including the clipping rule. Zero records what this graph establishes. Incomplete observations may conceal a relationship outside the graph. Contradictory signs and erroneous comparisons fall outside the guarantee.

## Independent checks and scope

The [standard-library audit](verify.py) counts the passing tables without Lean. It enumerates all 27² possible A and B columns. For each surviving pair, the remaining columns can be tested independently against their three words. Exactly one complete table survives. The [Lean proof](lean/Certificate.lean) additionally gives the lower bound for arbitrarily long questions. It represents each word in reverse order internally, so that the most recent input is the first list element.

These results concern this model and this rule. We have not assessed priority in the literature. The number of certificate questions and the numerical setting 44 in the earlier growth problem arise from independent calculations.
