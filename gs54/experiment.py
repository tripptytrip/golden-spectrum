"""GS54. Regenerate anonymous data, recover directions, and score the reserved set.
Only the observer and the final scorer see the coordinates of the catalogue."""
import csv
import json
import random
from pathlib import Path
import sys
from collections import Counter
from recover import lookup, reconstruct, rows_from_words, response_word, intersections
from incidence import recover as from_rows, relative_cuts


def read_columns(path):
    early,late = {},{}
    freq = Counter()
    for line in path.read_text().splitlines():
        p,z = line.split()
        p = int(p)
        assert len(z)==512 and set(z)<=set('012')
        t = early if p<=12421 else late
        t.setdefault(z,p)
        freq[p<=12421] += 1
    assert len(early)==26
    return early,{z:p for z,p in late.items() if z not in early},dict(
        early_primes=freq[True],early_distinct=len(early),
        later_primes=freq[False],later_distinct=len(late),
        repeats_from_early=len(late.keys() & early.keys()))


def to_mask(z,ids):
    return sum(1<<ids[3*i+int(x)] for i,x in enumerate(z))


def write(path,header,rows):
    with path.open('w',newline='') as dest:
        w = csv.writer(dest,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def project_rows(cols):
    return [sum(((c>>j)&1)<<i for i,c in enumerate(cols)) for j in range(1536)]


def signature(x,refs):
    return tuple((x&y).bit_count() for y in refs)


def check_cut_geometry(groups,ids,cuts,row_index):
    # Open the original labels only for comparison, with direction signs
    # and permutations eliminated by comparing all unordered pair cuts.
    n = len(groups)
    truth = {frozenset(ids[3*i+j] for j in range(3)):i for i in range(n)}
    masks = [truth[frozenset(t)] for t in groups]
    original = [sum((m>>j&1)<<i for i,m in enumerate(masks)) for j in range(10)]
    aligned = [sorted({row_index[x]//3 for x in t}) for t in groups]
    assert all(len(x)==1 for x in aligned)
    via_counts = [sum((m[0]>>j&1)<<i for i,m in enumerate(aligned)) for j in range(10)]
    assert cuts == relative_cuts(original,n) == relative_cuts(via_counts,n)


def run(path,out):
    out.mkdir(exist_ok=True,parents=True)
    rng = random.Random(5401)
    early,late,results = read_columns(path)
    ids = list(range(1536))
    rng.shuffle(ids)
    order = list(range(21))
    rng.shuffle(order)
    # Permute both labels and rows, retaining the first ten as a list of
    # reference positions for the smaller observation experiment.
    ix = [order.index(i) for i in range(10)]
    inputs = list(early)
    panel = [to_mask(inputs[i],ids) for i in order+list(range(21,26))]
    counts = [signature(c,panel[:21]) for c in panel[:21]]
    words,stats = reconstruct(counts)
    results['pairwise'] = stats
    refs = [panel[i] for i in ix]
    decode = lookup(words,ix)
    assert len(decode)==59049
    # Five more columns are given ten intersections each, no other data.
    calibration = [signature(c,refs) for c in panel[21:]]
    words += [decode[key] for key in calibration]
    obs = project_rows(panel)
    generated = rows_from_words(words)
    assert sorted(obs)==sorted(generated)
    index = {r:i for i,r in enumerate(generated)}
    assert len(index)==len(generated)
    row_index = [index[r] for r in obs]
    physical = [None]*1536
    for i,j in enumerate(row_index):
        physical[j] = i
    assert all(i is not None for i in physical)
    results['different_row_profiles'] = {k:len({x%2**k for x in obs}) for k in range(21,27)}
    groups,cuts,stats = from_rows(obs,len(panel))
    check_cut_geometry(groups,ids,cuts,row_index)
    results['anonymous_rows'] = stats
    results['reference_positions_zero_based'] = ix
    results['possible_patterns'] = len(decode)
    results['first_occurrences'] = list(early.values())
    # Compare the geometric reconstruction with every eligible new answer.
    # Predict in the order of anonymous 26-bit profiles. The only input at
    # prediction time is the ten-integer key.
    answers = []
    challenges = []
    labels = []
    correct = error = numerator = sham_valid = sham_correct = 0
    for k,(z,p) in enumerate(late.items()):
        x = to_mask(z,ids)
        key = signature(x,refs)
        word = decode[key]
        guess = response_word(word)
        truth = sum(((x>>i)&1)<<j for j,i in enumerate(physical))
        error += (truth^guess).bit_count()
        correct += truth==guess
        numerator += 1536
        labels.append([k,p])
        challenges.append([k,*key])
        answers.append([k,format(truth,'0384x')])
        # Shuffle which member was hit independently within each triple.
        sham = sum(1<<(3*j+rng.randrange(3)) for j in range(512))
        reduced = sum(((sham>>j)&1)<<i for j,i in enumerate(physical))
        key = signature(reduced,refs)
        if key in decode:
            sham_valid += 1
            sham_correct += response_word(decode[key])==sham
    assert error==0 and correct==len(late)
    results['validation'] = dict(new_patterns=len(late),exact_patterns=correct,
        binary_answers=numerator,errors=error,controls=len(late),
        controls_with_valid_counts=sham_valid,controls_exact=sham_correct)
    # No source identity or prime value in the reader-facing inputs.
    (out/'anonymous.txt').write_text(''.join(format(r,'026b')[::-1]+'\n' for r in obs))
    examples = {p:z for z,p in (early|late).items()
                if p in (3331,5869,20235421,4861,10099,20699101)}
    (out/'examples.json').write_text(json.dumps(examples,indent=2)+'\n')
    write(out/'intersections.csv',[f'T{i}'for i in range(21)],counts)
    write(out/'extra.csv',ix,calibration)
    write(out/'queries.csv',['test',*ix],challenges)
    write(out/'answers.csv',['test','yes_mask_in_generated_order'],answers)
    write(out/'primes.csv',['test','prime'],labels)
    write(out/'recovered.csv',['test',*[f'axis{i}' for i in range(10)]],
          [[j,*v] for j,v in enumerate(words)])
    (out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps(results,indent=2))


if __name__=='__main__':
    assert __debug__
    run(Path(sys.argv[1]),Path(sys.argv[2]))
