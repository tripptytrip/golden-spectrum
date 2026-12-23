def solve(A,b,q):
    table=[[x%q for x in r]+[v%q] for r,v in zip(A,b,strict=True)]
    for i in range(len(A)):
        j=next(j for j in range(i,len(A)) if table[j][i]%3)
        table[i],table[j]=table[j],table[i]
        z=pow(table[i][i],-1,q)
        table[i]=[(s*z)%q for s in table[i]]
        for j,r in enumerate(table):
            if i!=j:
                table[j]=[(x-r[i]*y)%q for x,y in zip(r,table[i])]
    return [r[-1] for r in table]
