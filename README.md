# Golden Spectrum

## Local-to-Global Rigidity of Ternary Equations on Folded Cubes

[Read the working paper](gs56/local.pdf) · [Explore the four-way hypothesis](HYPOTHESIS.md) · [Check the evidence](#reproduce-the-results) · [Related work](REFERENCES.md)

Can the answers to small prime divisibility tests reveal a much larger pattern, even if we erase the names of the primes and sequences?

A source is a sequence satisfying $v_{j+2}=18v_{j+1}-v_j$. A prime accepts it when it divides at least one term. We group the sources into triples. Some primes pick exactly one source in every group. **Can we recover the whole family of those choices using only observations where a prime accepts four sources in total?**

At seven factors we used 5,921 such four-source sets. The reconstruction predicted 2,187 full patterns on 64 groups. All 2,187 appeared in a later prime interval. There were no extra patterns. [See the experiment and its limits](gs56/README.md).

> **Research status** · This is an AI-assisted working release for independent review. It includes mathematical arguments, finite checks, counterexamples and a separate arithmetic hypothesis. Peer review and a comprehensive priority search remain outstanding.

### Why a tree appears

On every square, any three answers determine the fourth. On every cube, three routes to the opposite corner must agree. With the folded graph and the directions fixed, the working paper classifies these systems by trees with named edges and one colour marked. Each filled vertex below contributes one independent choice among three answers.

![Three seven-edge trees. The centre of a star gives three patterns, a path gives 81, and all the leaves of a star give 2,187.](trees.svg)

All three pass the ordinary cube test. A stronger condition compares diagonal rectangles on eight groups at a time. **When the rectangle supports are given**, the condition forces the star with its leaves marked. The proof is in [GS56, pp. 4–10](gs56/local.pdf#page=4).

The [hypothesis](HYPOTHESIS.md) asks whether prime arithmetic always supplies enough observations to recover this geometry and realise all its patterns for the specified catalogues. The four mathematical viewpoints are multidimensional consistency, maximum classes of VC dimension one, one-step nilspaces and affine Cartesian codes. [The literature notes](REFERENCES.md) identify what was already known.

### A case you can check

For one five-factor rectangle, the first three members $2,0,1$ force the last to be $0+1-2=2$ modulo three. This was the only entry missing from the 27 allowed cases through 300 million. We [recorded the prediction](gs56/rectangle.md) and then found the prime **425,821,969**, accepting exactly sources 3, 4, 20 and 24. All 48 recurrences were walked through their full periods for each of the 27 witnesses. [See the periods and zero indices](gs56/data/rectangle.csv).

### Read the three studies

| Study | Question | Files |
|---|---|---|
| **GS54** | How much geometry can anonymous intersections recover? When can pairwise counts mislead us? | [Paper](gs54/relations.pdf) · [Data and methods](gs54/README.md) |
| **GS55** | If we remove every one-third observation, do four positive answers suffice? | [Paper](gs55/four.pdf) · [Methods](gs55/README.md) · [65,610 witnesses](gs55/data/complete.txt) |
| **GS56** | Which local equations determine the global space? | [Main paper](gs56/local.pdf) · [Methods](gs56/README.md) · [Validation](gs56/data/validation.json) |

To use the interactive studies, download the [release ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.1.0/golden-spectrum-v0.1.0.zip), extract it and open **gs56/explore.html** in a browser. The other studies have their own explore.html files. All three work offline.

### Reproduce the results

From the repository root on Linux with Python 3.10 or newer, Bash and GNU core utilities, run the following commands. Python uses only the standard library. Leave assertions enabled.

~~~sh
python3 check_bridge.py
bash verify.sh --quick
~~~

The first check compares all affine words from both recovered maps with the later observations. The quick replay also verifies the study manifests, recreates the anonymous reconstructions and tests the tree and cube calculations. It takes about 12 seconds on the development machine.

For a fresh scan install g++ with C++20 support. Allow about 1.5 GB of available memory for the largest search. Each mode includes the earlier numerical checks.

~~~sh
bash verify.sh --full
bash verify.sh --search
~~~

The full mode regenerates observations, checks witnesses against recurrence terms and repeats the follow-up on the missing rectangle entry. Search mode repeats the two GS55 witness searches as well. See [verification notes](VERIFICATION.md) for what is checked and the limits of this evidence.

### Authorship and review

Michael ([tripptytrip](https://github.com/tripptytrip)) directed the research and its questions. **Rowan** is the name used in these notes for the OpenAI assistant that helped develop the arguments, write and run the software, analyse the results and draft the papers. The calculations have been replayed locally. An independent human review is welcome.

Please report counterexamples, relevant earlier work or replication results in [Issues](https://github.com/tripptytrip/golden-spectrum/issues). Include a page or file reference and, for a numerical discrepancy, the command and observed output. See [citation metadata](CITATION.cff). Each study includes [the licence notices for the bundled fonts](gs56/fonts/licenses.txt). This version does not assign a new project-wide licence.
