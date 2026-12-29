"""Reconcile JMeter transaction controllers with completed checks and Firestore counts."""
from pathlib import Path
import csv, json, math, sys

def calculate(folder):
    result={}
    for file in sorted(folder.glob("PT0?.json")):
        code=file.stem
        raw=json.loads(file.read_text(encoding="utf8"))
        if code=="PT08":
            images=json.loads((folder/"images.json").read_text())
            assert len(images)==20 and all(x[0]>0 and x[1]>0 and x[2]==0 for x in images)
            assert sorted(x[0] for x in images)[18]==raw["p95"]
            result[code]={**raw,"pass":raw["p95"]<=2000}
            continue
        with file.with_suffix(".jtl").open(encoding="utf8",newline="") as f:
            rows=list(csv.DictReader(f))
        samples=[x for x in rows if x["label"].startswith(code)]
        assert len(samples)==raw["n"]
        d={"raw":len(samples)}
        if code in ("PT06","PT07"):
            samples=[x for x in samples if x["responseMessage"].startswith("Number of samples in transaction")]
            d["checks"]=sum(x["label"]=="Kiem tra" for x in rows)
            d["commits"]=sum(x["label"]=="Ghi giao dich" and x["responseCode"]=="200" for x in rows)
            d["orders"]=raw["don"]
            d["deducted"]=raw["tru"]
            d["consistent"]=d["orders"]==d["deducted"]==d["commits"]
        assert samples
        duration=(max(int(x["timeStamp"])+int(x["elapsed"]) for x in samples)-min(int(x["timeStamp"]) for x in samples))/1000
        times=sorted(int(x["elapsed"]) for x in samples)
        n=len(times)
        errors=sum(x["success"]!="true" for x in samples)
        p95=times[math.ceil(.95*n)-1]
        d.update(n=n,unfinished=d["raw"]-n,p50=times[math.ceil(.5*n)-1],p95=p95,max=times[-1],
                 tps=round(n/duration,2),loi=errors,tl=round(100*errors/n,3))
        d["pass"]=p95<=2000 and errors/n<.01 and n/duration>=30
        result[code]=d
    return result

if __name__=="__main__":
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"results"
    for path in sorted(root.glob("perf_lan[12]")):
        data=calculate(path)
        print(path.name,[(k,d["p95"],d["pass"]) for k,d in data.items()])
        (path/"summary.json").write_text(json.dumps(data,indent=2))
