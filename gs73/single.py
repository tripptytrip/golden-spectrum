"""One ordinary ternary recurrence per degree, with no selectable starts."""
def sequence(d):
    terms=bytearray([0]*(d-1)+[1])
    n=0
    hits=[]
    while True:
        if terms[n]==0:hits.append(n)
        terms.append((terms[n]+terms[n+1])%3)
        n+=1
        if terms[-1] and not any(terms[n:n+d-1]):break
        assert n<(3**d-1)//2
    return n,terms,hits
