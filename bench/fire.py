import json, os, urllib.request, urllib.error
P = "demo-bg-shop"
FS = f"http://127.0.0.1:18080/v1/projects/{P}/databases/(default)/documents"
H = {"Authorization": "Bearer owner", "Content-Type": "application/json"}
_op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def call(m, url, body=None, headers=None):
    r = urllib.request.Request(url, method=m, headers=headers or H, data=None if body is None else json.dumps(body).encode())
    try:
        with _op.open(r, timeout=30) as f: return f.status, json.loads(f.read() or b"{}")
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b"{}")
def enc(v):
    if v is None: return {"nullValue": None}
    if isinstance(v, bool): return {"booleanValue": v}
    if isinstance(v, int): return {"integerValue": str(v)}
    if isinstance(v, float): return {"doubleValue": v}
    if isinstance(v, str): return {"stringValue": v}
    if isinstance(v, list): return {"arrayValue": {"values": [enc(x) for x in v]}}
    return {"mapValue": {"fields": {k: enc(x) for k, x in v.items()}}}
def dec(v):
    k, x = next(iter(v.items()))
    if k == "integerValue": return int(x)
    if k == "arrayValue": return [dec(i) for i in x.get("values", [])]
    if k == "mapValue": return {a: dec(b) for a, b in x.get("fields", {}).items()}
    return x
def fields(d): return {k: dec(v) for k, v in d.get("fields", {}).items()}
def get(path):
    s, d = call("GET", f"{FS}/{path}"); return fields(d) if s == 200 else None
def put(path, data, merge=False):
    q = "?" + "&".join(f"updateMask.fieldPaths={k}" for k in data) if merge else ""
    s, d = call("PATCH", f"{FS}/{path}{q}", {"fields": {k: enc(v) for k, v in data.items()}}); assert s == 200, d
def rm(path): call("DELETE", f"{FS}/{path}")
def ls(col):
    s, d = call("GET", f"{FS}/{col}?pageSize=300"); return {x["name"].split("/")[-1]: fields(x) for x in d.get("documents", [])}
SEED = json.load(open(os.path.join(os.path.dirname(__file__), "..", "seed.json"), encoding="utf8"))
AU = "http://127.0.0.1:19099"
def signup(email, pw):
    s, d = call("POST", f"{AU}/identitytoolkit.googleapis.com/v1/accounts:signUp?key=x", {"email": email, "password": pw, "returnSecureToken": True}, {"Content-Type": "application/json"})
    assert s == 200, d; return d["localId"]
def accounts():
    return call("POST", f"{AU}/identitytoolkit.googleapis.com/v1/projects/{P}/accounts:query", {})[1].get("userInfo", [])
def oob(): return call("GET", f"{AU}/emulator/v1/projects/{P}/oobCodes")[1].get("oobCodes", [])
def reset():
    call("DELETE", f"http://127.0.0.1:18080/emulator/v1/projects/{P}/databases/(default)/documents")
    call("DELETE", f"{AU}/emulator/v1/projects/{P}/accounts")
    w = []
    for c, k in (("products", "ma_san_pham"), ("thuong_hieu", "ma_thuong_hieu")):
        for p in SEED[c]: w.append({"update": {"name": f"projects/{P}/databases/(default)/documents/{c}/{p[k]}", "fields": {a: enc(b) for a, b in p.items()}}})
    s, d = call("POST", f"{FS}:commit", {"writes": w}); assert s == 200, d
    u = {}
    for name, role, ten in (("khach1", "customer", "Nguyễn Lan"), ("khach2", "customer", "Trần Minh"), ("admin", "admin", "Quản trị")):
        u[name] = signup(f"{name}@bgshop.test", "abc123")
        put(f"users/{u[name]}", {"ten_kh": ten, "email": f"{name}@bgshop.test", "dien_thoai": "0981234567", "dia_chi": "", "role": role})
    return u
def luat(tep):
    """Nap tep luat bao mat vao bo gia lap Firestore"""
    s, d = call("PUT", f"http://127.0.0.1:18080/emulator/v1/projects/{P}:securityRules", {"rules": {"files": [{"name": "firestore.rules", "content": open(tep, encoding="utf8").read()}]}}); assert s == 200, d
def token(email, pw="abc123"):
    return call("POST", f"{AU}/identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=x", {"email": email, "password": pw, "returnSecureToken": True}, {"Content-Type": "application/json"})[1]["idToken"]
