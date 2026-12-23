"""Independent archives and restarts can be fitted concurrently."""
import json,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from train import experiments,train

def run(args):
    return train(*args)

def main():
    data=json.loads(Path(sys.argv[1]).read_text())
    cases=((name,obs,mode,seed) for name,obs in data.items() for mode,seed in experiments(name))
    with Path(sys.argv[2]).open("w") as f,ProcessPoolExecutor(int(sys.argv[3])) as executor:
        for rec in executor.map(run,cases):
            print(json.dumps(rec,separators=(",",":")),file=f,flush=True)
            print(rec["name"],rec["mode"],rec["seed"],rec["loss"],rec["radius"],rec.get("first","fail"),rec.get("training_cost","-"),flush=True)
if __name__=="__main__":main()
