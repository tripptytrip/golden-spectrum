"""Optional second calculation with python-flint. No cofactor or path formula for ranks."""
from flint import fmpz_mat, nmod_mat
from doubling import make, signs
from panels import path


def local():
    for n in (8,16,32,64,128,256,512):
        for kind in (["standard"] if n == 8 else ["standard","larger","repeat"]):
            b = make(n,kind)
            H = signs(b)
            assert fmpz_mat([b.weights])*fmpz_mat(H) == fmpz_mat(1,n-1)
            assert abs(int(fmpz_mat(H[1:]).det())) == 1 << (n-2)
        print("Direct maximal minor and relation",n,"rows")


def full():
    for n in (8,16,32,64,128,256):
        E = (400-n)//3
        count = 0
        for e,rows in enumerate(path(n,E,401)):
            M = [[1-2*((row>>j)&1) for j in range(401)] for row in rows]
            assert nmod_mat(M,3).rank() == 401-(e>0)
            assert abs(int(fmpz_mat(M).det())) == (3**e)<<400
            count += 1
        print("Direct full sign determinants and ranks modulo three",n,"weights",count,"panels")


if __name__ == "__main__":
    local()
    full()
