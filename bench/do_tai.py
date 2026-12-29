"""Chay JMeter PT01 den PT07 va do PT08 bang Selenium, sau do tong hop so lieu."""
import csv, json, os, shutil, statistics as st, subprocess, sys, time
D = os.path.dirname(os.path.abspath(__file__)); G = os.path.dirname(D); sys.path.insert(0, D); LAN = os.environ.get("LAN", "1")
import fire
from pathlib import Path
assert LAN in ('1','2')
if os.getenv('GCLOUD_PROJECT')!='demo-bg-shop' or os.getenv('FIRESTORE_EMULATOR_HOST')!='127.0.0.1:18080' or os.getenv('FIREBASE_AUTH_EMULATOR_HOST')!='127.0.0.1:19099': sys.exit("Use emulators:exec. See bench/README.md")
class c:
    LUAT=G+("/open.rules" if LAN=="1" else "/fixed/firestore.rules")
JM = os.environ["JMETER_JAR"]; O = f"{G}/results/perf_lan{LAN}"; os.makedirs(O, exist_ok=True)
subprocess.run([sys.executable, D + "/tao_jmx.py"], check=True); fire.luat(c.LUAT)
def chuan_bi():
    fire.reset()
    for i in range(1, 51):
        u = fire.signup(f"tai{i}@bgshop.test", "abc123"); fire.put(f"users/{u}", {"role": "customer", "email": f"tai{i}@bgshop.test"}); fire.put(f"products/t{i}", {"ten_san_pham": f"Tai {i}", "gia": 100000, "so_luong_ton": 1000000, "trang_thai": "con_hang"})
def dem_don():
    n, tk = 0, None
    while True:
        s, d = fire.call("GET", f"{fire.FS}/orders?pageSize=300&mask.fieldPaths=status" + (f"&pageToken={tk}" if tk else "")); n += len(d.get("documents", [])); tk = d.get("nextPageToken")
        if not tk: return n
R = {}
for k in [x for x in os.environ.get("CHI", "PT01,PT02,PT03,PT04,PT05,PT06,PT07").split(",") if x != "PT08"]:
    chuan_bi(); f = f"{O}/{k}.jtl"; assert k in [f"PT{i:02}" for i in range(1,8)] and not os.path.exists(f), "Archive existing JTL first"
    e = {a: b for a, b in os.environ.items() if a != "JAVA_TOOL_OPTIONS"}; subprocess.run([os.environ.get("JM_JAVA","java"), "-Xmx768m","-jar",JM, "-n", "-t", f"{D}/{k}.jmx", "-l", f, "-j", f"{O}/{k}.log"], env=e, check=True, stdout=subprocess.DEVNULL,timeout=185)
    r = [x for x in csv.DictReader(open(f, encoding="utf8")) if x["label"].startswith(k)]; t = sorted(int(x["elapsed"]) for x in r); q = lambda p: t[min(len(t) - 1, int(-(-p * len(t) // 1)) - 1)]
    a, b = min(int(x["timeStamp"]) for x in r), max(int(x["timeStamp"]) + int(x["elapsed"]) for x in r); loi = sum(x["success"] != "true" for x in r)
    R[k] = dict(n=len(t), p50=q(.5), p95=q(.95), p99=q(.99), max=t[-1], loi=loi, tl=round(100 * loi / len(t), 2), tps=round(len(t) / ((b - a) / 1000), 1))
    R[k]["giay"] = round((b - a) / 1000, 2)
    if k in ("PT06", "PT07"): R[k].update(don=dem_don(), tru=sum(1000000 - fire.get(f"products/t{i}")["so_luong_ton"] for i in range(1, 51)))
    print(k, R[k], flush=True)
    with open(f"{O}/{k}.json","w") as out: json.dump(R[k],out,indent=2)
if "PT08" in os.environ.get("CHI","PT08"):
    from selenium import webdriver
    from selenium.webdriver.support.ui import WebDriverWait
    fire.reset()
    T=[]
    opts=webdriver.ChromeOptions()
    for a in ["--headless=new","--window-size=1366,900","--lang=vi"]: opts.add_argument(a)
    with webdriver.Chrome(options=opts) as driver:
        for i in range(20):
            driver.get("about:blank")
            driver.execute_cdp_cmd("Storage.clearDataForOrigin",{"origin":"http://127.0.0.1:"+("8000" if LAN=="1" else "8001"),"storageTypes":"all"})
            driver.execute_cdp_cmd("Network.clearBrowserCache",{})
            driver.execute_cdp_cmd("Network.setCacheDisabled", {"cacheDisabled":True})
            driver.get("http://127.0.0.1:"+("8000" if LAN=="1" else "8001")+"/Select/Select_UI.php?page=1")
            WebDriverWait(driver,30).until(lambda d:d.execute_script("return document.querySelectorAll('.item_product_main').length===8 && [...document.images].every(i=>i.complete)"))
            x=driver.execute_script("const e=performance.getEntriesByType('resource').filter(e=>e.name.includes('/images/'));return [Math.round(Math.max(...e.map(x=>x.responseEnd))),Math.round(e.reduce((a,x)=>a+x.encodedBodySize,0)/1024),[...document.querySelectorAll('.item_product_main img')].filter(i=>!i.naturalWidth).length]")
            assert x[0] and x[1] and not x[2],x
            T.append(x)
            print("PT08",i+1,x,flush=True)
            with open(O+"/images.json","w") as out:json.dump(T,out)
        driver.get("about:blank")
    t=sorted(x[0] for x in T)
    with open(O+"/PT08.json","w") as out:json.dump(dict(n=20,p50=t[9],p95=t[18],max=t[-1],loi=0,kb=T[0][1]),out)
