"""Replay every allowed report. Optimal costs never enter the network at evaluation."""
from functools import lru_cache
from pathlib import Path
import csv,json,sys
import numpy as np
from core import Bank,banks,features,members,successor,damage,damaged,Follow,followup

def csvout(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def load(path):
    models=json.loads(path.read_text())
    return {k:[{key:np.array(v) for key,v in net.items()} for net in group] for k,group in models.items()}

def neural(X,net):
    n=len(net["center"])
    z=((X[:,:n]-net["center"])/net["scale"]).clip(-4,4)
    return np.tanh(z@net["W"]+net["b"])@net["w"]

def records(rows):
    return [(i,f,g,damaged(r,f,g)) for i,r in enumerate(rows) for f,g in damage(len(r))]

def fixed_order(bank,worlds):
    """Best single permutation with the same early stop, by subset DP."""
    n,k=bank.n,bank.k
    agree=[[sum(1<<i for i,(_,_,_,r) in enumerate(worlds) if r[j] in (letter,"?"))
            for j in range(n)] for letter in "01"]
    full=(1<<len(worlds))-1
    zero=[[full]*k]
    live=[[full]*k]
    open_count=[len(worlds)]
    for S in range(1,1<<n):
        j=(S&-S).bit_length()-1
        prev=S^(1<<j)
        z=[];l=[];seen=ambiguous=0
        for i,row in enumerate(bank.rows):
            ok=agree[int(row[j])][j]
            z.append(zero[prev][i]&ok)
            valid=(live[prev][i]&ok)|zero[prev][i]
            l.append(valid)
            ambiguous|=valid&seen
            seen|=valid
        assert seen==full
        open_count.append(ambiguous.bit_count())
        zero.append(z); live.append(l)
    assert open_count[-1]==0
    @lru_cache(None)
    def cost(subset):
        if not open_count[subset]:return 0,()
        best=min((t,(j,)+tail) for j in members(bank.root[0]^subset)
                 for t,tail in [cost(subset|(1<<j))])
        return open_count[subset]+best[0],best[1]
    return cost(0)

class Reader:
    def __init__(self,bank,models,order):
        self.bank,self.models,self.order=bank,models,order
        self.cache={}
        self.more=Follow(bank) if "follow" in models else None
    def decisions(self,s):
        if s in self.cache:return self.cache[s]
        js=list(members(s[0]))
        X=np.array(self.more.inputs(s) if self.more else features(self.bank,s))
        def pick(scores):
            return js[np.argmax(np.round(scores,8))]
        acts={"order":js[0],"balance":pick(X[:,8]),"eliminate":pick(X[:,9]),
              "information":pick(X[:,11])}
        if self.more:
            # Use first-step information to break ties in the two-step total.
            acts["two"] = js[max(range(len(js)),key=lambda z:(
                round(X[z,11]+X[z,36],8),round(X[z,11],8)))]
        for group,nets in self.models.items():
            scores=np.array([neural(X,net) for net in nets])
            acts[group]=pick(scores.mean(axis=0))
            for v,net in zip(scores,nets):
                acts[group+str(int(net["seed"]))]=pick(v)
        self.cache[s]=acts
        return acts
    def run(self,method,read,trace=False):
        s=self.bank.root
        path=[]
        while (s[1]|s[2]).bit_count()>1 and s[0]:
            if method=="oracle":
                labels=self.bank.labels(s)
                j=list(members(s[0]))[labels.index(0)]
            elif method=="fixed":
                j=self.order[len(path)]
            else:
                j=self.decisions(s)[method]
            assert s[0]&(1<<j)
            symbol=read(j)
            t=successor(s,j,self.bank.tests[j])["01?".index(symbol)]
            path.append((j,symbol,t[1],t[2]) if trace else j)
            s=t
        keep=s[1]|s[2]
        return (keep.bit_length()-1 if keep.bit_count()==1 else -1),path

METHODS=["order","fixed","balance","eliminate","information","split17","split49","split83",
         "split","pairs17","pairs49","pairs83","pairs","oracle"]

EXTRA = ["two","wide17","wide49","wide83","wide","follow17","follow49","follow83","follow"]
def score(name,table,models,methods=METHODS):
    bank=Bank(table)
    worlds=records(table)
    ideal=bank.solve(True)
    best,order=fixed_order(bank,worlds)
    reader=Reader(bank,models,order)
    for method in methods:
        total=clean=wrong=worst=0
        for i,f,g,obs in worlds:
            actual,path=reader.run(method,obs.__getitem__)
            wrong+=int(actual!=i)
            total+=len(path)
            worst=max(worst,len(path))
            if f==g==-1:clean+=len(path)
        assert wrong==0 and total>=ideal
        if method=="oracle":assert total==ideal
        if method=="fixed":assert total==best
        yield dict(bank=name,states=bank.k,tests=bank.n,method=method,records=len(worlds),
                   errors=wrong,cost=total,mean=round(total/len(worlds),8),
                   clean_cost=clean,clean=round(clean/bank.k,8),worst=worst,
                   extra=total-ideal,dp_states=len(bank.states))
    bank.clear()

def summarize(scores,titles,methods):
    for title in titles:
        print(title,"mean queries per panel / clean mean / worst / panels at optimum")
        for method in methods:
            items=[x for x in scores if x["bank"].startswith(title) and x["method"]==method]
            mean=lambda key:sum(x[key] for x in items)/len(items)
            print(f"{method:12} {mean('mean'):.5f} {mean('clean'):.5f} {max(x['worst'] for x in items)} {sum(x['extra']==0 for x in items)}/{len(items)}")

if __name__=="__main__":
    out=Path(sys.argv[1])
    models=load(Path(sys.argv[2]))
    if len(sys.argv)>3:
        models.update(load(Path(sys.argv[3])))
        test=followup()
        (out/"fresh.json").write_text(json.dumps(test,indent=2)+"\n")
        methods=METHODS+EXTRA
        groups=["fresh"]
        filename="fresh-scores.csv"
    else:
        train,test=banks()
        (out/"panels.json").write_text(json.dumps({"training":train,"evaluation":test},indent=2)+"\n")
        groups=["random","plane","cooler"]
        methods=METHODS
        filename="scores.csv"
    scores=[s for name,table in test.items() for s in score(name,table,models,methods)]
    csvout(out/filename,scores)
    summarize(scores,groups,methods)
