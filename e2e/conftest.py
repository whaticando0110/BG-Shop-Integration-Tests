import json, os, re, sys, time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); GOC = os.path.dirname(HERE)
import fire, khung, phu
LAN = os.environ.get("LAN", "1")               # 1: ma nguon goc, 2: ban da sua
BASE = "http://127.0.0.1:" + ("8000" if LAN == "1" else "8001"); SRC = os.path.join(GOC, "orig" if LAN == "1" else "fixed"); TAG = "lan" + LAN
KH = "http://127.0.0.1:8002"; RES = {}; os.makedirs(HERE + "/shots", exist_ok=True); os.makedirs(GOC + "/results", exist_ok=True)
LUAT = os.path.join(GOC, "open.rules" if LAN == "1" else "fixed/firestore.rules")
class B:
    def __init__(s, bf=False):
        o = webdriver.ChromeOptions()
        for a in ("--headless=new", "--window-size=1366,900", "--hide-scrollbars", "--lang=vi"): o.add_argument(a)
        px = os.environ.get("HTTPS_PROXY")
        if px: o.add_argument(f"--proxy-server={px}"); o.add_argument("--proxy-bypass-list=127.0.0.1;localhost")
        if not bf: o.add_argument("--disable-features=BackForwardCache")
        o.set_capability("goog:loggingPrefs", {"browser": "ALL"}); o.set_capability("unhandledPromptBehavior", "ignore")
        s.d = webdriver.Chrome(options=o); s.d.set_page_load_timeout(40); s.d.set_script_timeout(40)
    def go(s, p): s.d.get(BASE + p)
    def el(s, css): return s.wait(lambda: s.d.find_element(By.CSS_SELECTOR, css))
    def els(s, css): return s.d.find_elements(By.CSS_SELECTOR, css)
    def txt(s, css): return s.el(css).text
    def val(s, css): return s.el(css).get_attribute("value")
    def click(s, css): s.wait(lambda: s.el(css).is_displayed()); s.el(css).click()
    def js(s, c, *a): return s.d.execute_script(c, *a)
    def ajs(s, c, *a):
        """Chay ma bat dong bo, tra ve {ok} hoac {loi}"""
        r = s.d.execute_async_script("const _x=arguments[arguments.length-1];const A=[...arguments].slice(0,-1);(async()=>{" + c + "})().then(v=>_x({ok:v===undefined?null:v}),e=>_x({loi:e.message||String(e)}))", *a); return r
    def fill(s, css, v): e = s.el(css); e.clear(); e.send_keys(v)
    def setnum(s, css, v): s.js("const e=document.querySelector(arguments[0]);e.value=arguments[1];e.dispatchEvent(new Event('change',{bubbles:true}));", css, str(v))
    def wait(s, f, t=15):
        def g(_):
            try: return f()
            except Exception as e:
                if "alert" in type(e).__name__.lower(): raise
                return False
        return WebDriverWait(s.d, t, 0.05).until(g)
    def url(s, part): return s.wait(lambda: part in s.d.current_url)
    def alert(s, t=15, ok=True):
        def f(_):
            try: return s.d.switch_to.alert
            except Exception: return False
        a = WebDriverWait(s.d, t, 0.05).until(f); x = a.text; (a.accept if ok else a.dismiss)(); return x
    def boalert(s):
        try: x = s.d.switch_to.alert.text; s.d.switch_to.alert.accept(); return x
        except Exception: return ""
    def login(s, who="khach1", pw="abc123"):
        s.go("/Login/Login_UI.php"); s.san(); s.fill("#loginEmail", f"{who}@bgshop.test"); s.fill("#loginPassword", pw); s.click("#btnLogin")
        s.url("/Admin/Product_admin.php" if who == "admin" else "/Select/Select_UI.php")
        if who == "admin": s.wait(lambda: len(s.els("#productTableBody tr")) >= 40)
    def san(s): s.wait(lambda: s.js("const e=performance.getEntriesByType('resource').filter(x=>x.name.includes('Firebase.js'));return document.readyState==='complete'&&e.length>0&&e[0].responseEnd>0")); time.sleep(.15)
    def detail(s, ma): s.go(f"/Select_detail/Product_detail_UI.php?ma_san_pham={ma}&page=1"); s.wait(lambda: s.txt("#itemPrice") != "0₫" or "không" in s.txt("#itemName").lower()); time.sleep(.3)
    def shot(s, name): time.sleep(.4); s.d.save_screenshot(f"{HERE}/shots/{TAG}_{name}.png")
    def cart(s, uid, items, **them):
        P = {str(p["ma_san_pham"]): p for p in fire.SEED["products"]}
        fire.put(f"carts/{uid}", {"items": [{"docId": str(m), "ma_san_pham": m, "ten_san_pham": P[str(m)]["ten_san_pham"], "gia": P[str(m)]["gia"], "anh_chinh": P[str(m)]["anh_chinh"], "quantity": q} for m, q in items]})
    def opencart(s, n):
        s.go("/Cart/Cart_UI.php"); s.wait(lambda: len(s.els(".product-detail")) == n if n else "đang trống" in s.txt("#cartItemsContainer"))
    # tang mo dun, khong thao tac giao dien
    def mo(s, trang, q=""): s.d.get(f"{KH}/real/{trang}{q}")
    def vao(s, who="khach1"):
        s.mo("Login/Login_UI.php"); r = s.ajs("const m=await import('/real/Login/Login.js');return (await m.loginUser(A[0],'abc123')).userData.role", f"{who}@bgshop.test"); assert "ok" in r, r; return r["ok"]
    def gio(s, n):
        s.mo("Cart/Cart_UI.php"); r = s.ajs("window.M=await import('/real/Cart/Cart.js');for(let i=0;i<200&&!(M._user()&&M._get().length===A[0]);i++)await new Promise(r=>setTimeout(r,25));return M._get().length", n); assert r.get("ok") == n, r
    def dat(s):
        """Goi ham xu ly dat hang, tra ve thong bao"""
        s.js("document.getElementById('cartMsg').textContent='';document.getElementById('btnCheckout').click()"); s.wait(lambda: s.js("const t=document.getElementById('cartMsg').textContent;return t&&!t.startsWith('Đang')"), 60); return s.js("return document.getElementById('cartMsg').textContent")
    def spham(s, ma):
        s.mo("Select_detail/Product_detail_UI.php", f"?ma_san_pham={ma}"); r = s.ajs("window.M=await import('/real/Select_detail/Product_detail.js');for(let i=0;i<200&&!(M._user()&&M._sp());i++)await new Promise(r=>setTimeout(r,25));return !!M._sp()"); assert r.get("ok"), r
    def them(s, q): return s.ajs("document.getElementById('quantityInput').value=A[0];await M.addToCart(false);return document.getElementById('detailMsg').textContent", str(q))
@pytest.fixture(scope="session", autouse=True)
def may_khung(): v = khung.tao(SRC, 8002); yield; v.shutdown()
@pytest.fixture(scope="session", autouse=True)
def nap_luat():
    try: fire.luat(LUAT)
    except Exception: raise
    yield
@pytest.fixture
def u(): return fire.reset()
@pytest.fixture
def mk(u):
    L = []
    def f(bf=False): L.append(B(bf)); return L[-1]
    yield f
    for b in L: b.d.quit()
@pytest.fixture
def b(mk): return mk()
# ---- don vi: mot trinh duyet, moi ca nap lai trang va thu du lieu bao phu
PHU = {}
@pytest.fixture(scope="session")
def _ut():
    b = B(); b.d.execute_cdp_cmd("Profiler.enable", {}); b.d.execute_cdp_cmd("Profiler.startPreciseCoverage", {"callCount": True, "detailed": True}); yield b; b.d.quit(); ghi_phu()
@pytest.fixture
def ut(_ut):
    def nap(trang, mod, q="", tra=None):
        _ut.d.get(f"{KH}/mock/{trang}{q}"); _ut.js("window.__fb={goi:[],tra:arguments[0]};window.scrollTo=()=>{};sessionStorage.clear()", tra or {}); r = _ut.ajs(f"window.M=await import('/mock/{mod}?lan={time.time_ns()}')"); assert "ok" in r, r; return _ut
    yield nap
    for f in _ut.d.execute_cdp_cmd("Profiler.takePreciseCoverage", {})["result"]:
        if "/mock/" in f["url"] and ".js?lan=" in f["url"]: PHU.setdefault(f["url"].split("/mock/")[1].split("?")[0], []).append(f["functions"])
HAM = [("Login/Login.js", x) for x in ("validateRegisterForm", "mapAuthError", "registerUser", "loginUser", "resetPassword")] + [("Select/Select.js", x) for x in ("formatPrice", "getCurrentPage", "renderPage")] + [("Select_detail/Product_detail.js", "getValidatedQuantity"), ("Cart/Cart.js", "updateCartTotal")]
def ghi_phu():
    o = {}
    for f, h in HAM:
        if f in PHU: o[h] = dict(tep=f, **phu.do_phu(phu.Tep(open(os.path.join(SRC, f), encoding="utf8", newline="").read()), h, PHU[f]))
    json.dump(o, open(f"{GOC}/results/{TAG}_baophu.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    r = (yield).get_result()
    if r.when == "call" or r.outcome != "passed":
        m = re.match(r"test_([A-Z]+\d+)", item.name) or re.search(r"\[([A-Z]+\d+)", item.name)
        k = "blocked" if r.outcome == "skipped" else r.outcome
        if m: RES[m.group(1)] = {"kq": k, "giay": round(r.duration, 3), "loi": (str(call.excinfo.value)[:500] if call.excinfo else "")}
def pytest_sessionfinish():
    p = f"{GOC}/results/{TAG}.json"; d = {}
    d.update(RES); json.dump(d, open(p, "w", encoding="utf8"), ensure_ascii=False, indent=1)

@pytest.fixture(autouse=True)
def record_it(request):
    yield
    name=request.node.name.split('_')[1]
    if not name.startswith("IT"): return
    data={"orders":[{k:v.get(k) for k in ("totalAmount","status")} for v in fire.ls("orders").values()],
          "stock":{i:fire.get("products/"+i).get("so_luong_ton") for i in ("1","2") if fire.get("products/"+i)},
          "carts":[[(i.get("ma_san_pham"),i.get("quantity")) for i in v.get("items",[])] for v in fire.ls("carts").values()],
          "accounts":len(fire.accounts())}
    with open(f"{GOC}/results/{TAG}_{name}.json","w",encoding="utf8") as out: json.dump(data,out,ensure_ascii=False,indent=2)
