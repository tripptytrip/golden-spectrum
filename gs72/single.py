"""One ordinary ternary recurrence per degree, with no selectable starts."""
def independent(rows,width):
    pivots={}
    for v in rows:
        a=list(v)
        for k in sorted(pivots):
            if a[k]:a=[(x-a[k]*y)%3 for x,y in zip(a,pivots[k])]
        k=next((i for i,x in enumerate(a) if x),None)
        if k is not None:
            pivots[k]=[(x*a[k])%3 for x in a]
            if len(pivots)==width:break
    return len(pivots)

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

def table(d):
    n,s,hits=sequence(d)
    assert n==(3**d-1)//2 and d<=6
    while len(s)<2*n:s.append((s[-d]+s[-d+1])%3)
    return [[s[a+b] for b in hits] for a in hits]

def run():
    print('d projective_period projective_space zeros full_hyperplane hit_span measured_square_rank nonzero_cells')
    for d in range(2,14):
        n,s,hits=sequence(d)
        assert independent((s[i:i+d] for i in range(d)),d)==d
        h=independent((s[i:i+d] for i in hits),d-1)
        r=cells='-'
        if d<=7:
            while len(s)<2*n:s.append((s[-d]+s[-d+1])%3)
            D=[[s[a+b] for b in hits] for a in hits]
            r=independent(D,len(hits))
            cells=sum(bool(x) for row in D for x in row)
            assert h==d-1 and r==d-2
        print(d,n,(3**d-1)//2,len(hits),(3**(d-1)-1)//2,h,r,cells)
    # Degree seven splits into factors of degrees two and five.
    a=[2,1,1]
    b=[1,2,0,2,2,1]
    product=[sum(a[i]*b[j] for i in range(3) for j in range(6) if i+j==n)%3 for n in range(8)]
    assert product==[2,2,0,0,0,0,0,1]
    assert (3**2-1)*(3**5-1)//2==968
    assert ((3**6-1)-(3**4-1)-(3-1))//2==323
if __name__=='__main__':run()
