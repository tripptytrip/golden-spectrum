"""Compare equal-size sign matrices in an ideal linear noise model."""
import csv
from sweep import binary,np
from probe import matrix_rows,rows

def sign(masks):
    out=np.ones((401,401))
    out[1:,1:]-=2*binary(masks)
    return out

def char(p):
    sq={j*j%p for j in range(1,p)}
    return np.array([[0 if i==j else 1 if (i-j)%p in sq else -1 for j in range(p)]
                     for i in range(p)],dtype=float)
def cyclic():
    return np.eye(401)+char(401)
def border():
    H=np.ones((20,20))
    H[1:,0]=-1
    H[1:,1:]=char(19)+np.eye(19)
    assert np.array_equal(H@H.T,20*np.eye(20))
    A=np.kron(H,H)
    b=H.ravel()
    assert np.array_equal(A@b,20*b)
    M=np.ones((401,401))
    M[:400,:400]=A
    M[400,:400]=M[:400,400]=b
    M[400,400]=-1
    return M

def compare(M):
    assert M.shape==(401,401) and np.all(abs(M)==1)
    v=np.linalg.svd(M,compute_uv=False)
    # All inner products are sums of 401 signed units, exact in binary64.
    def distance(A):
        S=A@A.T
        np.fill_diagonal(S,0)
        return (401-int(np.max(np.abs(S))))//2
    d1,d2=distance(M),distance(M.T)
    return d1,d2,(d1-1)//2,(d2-1)//2,v[0]/v[-1],np.linalg.norm(1/v)

def run():
    with open('sensing.csv','w') as h:
        w=csv.writer(h,lineterminator='\n')
        w.writerow(['design','row_distance','column_distance','row_flips','column_flips','kappa2','noise_rms'])
        for name,M in [('cyclic',cyclic()),('bordered',border()),('GS60',sign(rows('old.hex')))]+[
                (str(e),sign(matrix_rows(e))) for e in range(820,834)]:
            w.writerow([name,*compare(M)])
if __name__=='__main__':
    run()
