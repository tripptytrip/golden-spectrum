"""Optional direct checks. The elimination here never uses the path recurrence."""
from flint import fmpz_mat, nmod_mat
from panels import panels
from doubling import by_fours, signs, make


def determinant(a):
    # Subtract the first row and extract two from each difference.
    return abs(int(fmpz_mat([a[0]]+[
        [(v-w)//2 for v,w in zip(row,a[0],strict=True)] for row in a[1:]]).det()))


def main():
    count = 0
    drops = 0
    for g,b,e,rows in panels():
        a = [[1-2*((r>>j)&1) for j in range(401)] for r in rows]
        assert determinant(a)==g*b**e
        assert determinant([r[:15]+r[16:] for r in a[1:]])==1
        loss = g%3==0 or b==3
        assert nmod_mat(a,3).rank()==401-loss
        drops += loss
        count += 1
        if b==11 and e==10:
            print("Direct checks through gap",g,"panels",count)
    print("Rank 400 modulo three",drops,"rank 401",count-drops)
    for n in (8,12,16,32,104,320):
        g = n//4+1
        G = set(range(1,n//4+1)) | {n//2} | set(range(3*n//4+2,n+1))
        b = make(n) if n&(n-1)==0 else by_fours(n)
        h = signs(b)
        a = [r+[-1 if i in G else 1] for i,r in enumerate(h,1)]
        assert determinant(a)==g and determinant(h[1:])==1
        assert nmod_mat(a,3).rank()==n-(g%3==0)
        print("Maximum gap column",n,"weights, normalized determinant",g)


if __name__=="__main__":
    main()
