"""May chu khung cho kiem thu don vi va tich hop.
/mock/...  nap tung mo dun JavaScript voi Firebase gia (doi tuong gia)
/real/...  nap tung mo dun JavaScript voi Firebase SDK that, noi toi bo gia lap
Khung lay HTML goc, bo the script de khong co ma nao tu chay. Tep nguon tren dia khong bi sua."""
import json, mimetypes, os, re, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
G = "https://www.gstatic.com/firebasejs/10.14.1/firebase-"
MO = {  # mo cac ham noi bo cho ca kiem thu, phan them nam sau dong cuoi nen khong doi vi tri ma goc
 "Login/Login.js": ("", "mapAuthError"),
 "Select/Select.js": ("function _set(v){cachedProducts=v}", "formatPrice, getCurrentPage, renderPage, initProducts, _set"),
 "Select_detail/Product_detail.js": ("function _set(v){currentProduct=v} function _user(){return currentUser} function _sp(){return currentProduct}", "getValidatedQuantity, addToCart, loadProductDetail, _set, _user, _sp"),
 "Cart/Cart.js": ("function _set(v){cartItems=v} function _get(){return cartItems} function _user(){return currentUser}", "updateCartTotal, saveCart, _set, _get, _user"),
 "Profile/Profile.js": ("function _user(){return currentUser}", "loadOrders, _user"),
}
MOCK = """
const S = window.__fb = window.__fb || { goi: [], tra: {} };
const f = (n) => (...a) => { S.goi.push([n, a.map((x) => (x && x.path) || x)]); const t = S.tra[n]; if (t && t.loi) return Promise.reject(Object.assign(new Error(t.loi), { code: t.loi })); return typeof t === 'function' ? t(...a) : t; };
const p = (n) => (...a) => Promise.resolve(f(n)(...a));
export const initializeApp = () => ({}), getAuth = () => ({}), getFirestore = () => ({}), onAuthStateChanged = () => () => {}, serverTimestamp = () => 'TS';
export const doc = (db, ...x) => ({ path: x.join('/') }), collection = (db, x) => ({ path: x }), query = (c) => c, where = () => ({});
export const createUserWithEmailAndPassword = p('createUser'), signInWithEmailAndPassword = p('signIn'), sendPasswordResetEmail = p('reset'), signOut = p('signOut'), deleteUser = p('deleteUser');
export const getDoc = (...a) => { const t = S.tra.getDoc; S.goi.push(['getDoc', [a[0].path]]); return Promise.resolve({ exists: () => t !== undefined, data: () => t }); };
export const getDocs = (...a) => Promise.resolve({ empty: true, forEach() {} });
export const setDoc = p('setDoc'), addDoc = p('addDoc'), updateDoc = p('updateDoc'), deleteDoc = p('deleteDoc'), runTransaction = p('runTransaction');
"""
NOI = """
import { connectAuthEmulator } from "%sauth.js"; import { connectFirestoreEmulator } from "%sfirestore.js";
connectAuthEmulator(auth, "http://127.0.0.1:9099", { disableWarnings: true }); connectFirestoreEmulator(db, "127.0.0.1", 8080);
""" % (G, G)
def tao(goc, cong):
    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        def log_message(s, *a): pass
        def gui(s, ma, kieu, nd):
            s.send_response(ma); s.send_header("Content-Type", kieu); s.send_header("Content-Length", str(len(nd))); s.send_header("Cache-Control", "no-store"); s.end_headers(); s.wfile.write(nd)
        def do_GET(s):
            d = s.path.split("?")[0]
            if d == "/fb.mjs": return s.gui(200, "text/javascript", MOCK.encode())
            che, _, f = d.lstrip("/").partition("/"); tep = os.path.join(goc, f)
            if che not in ("mock", "real") or not os.path.isfile(tep): return s.gui(404, "text/plain", b"")
            if f.endswith((".php", ".html")):
                h = re.sub(r"<script[\s\S]*?</script>|<\?php[\s\S]*?\?>|<link[^>]*>", "", open(tep, encoding="utf8").read())
                if che == "mock": h = h.replace("<head>", '<head><script type="importmap">' + json.dumps({"imports": {G + x: "/fb.mjs" for x in ("app.js", "auth.js", "firestore.js")}}) + "</script>", 1)
                return s.gui(200, "text/html; charset=utf-8", h.encode())
            if f.endswith(".js"):
                c = open(tep, encoding="utf8", newline="").read()
                if f in MO: c += f"\n{MO[f][0]}\nexport {{ {MO[f][1]} }};"
                if f == "Connection/Firebase.js" and che == "real": c += "\n" + NOI
                return s.gui(200, "text/javascript; charset=utf-8", c.encode())
            s.gui(200, mimetypes.guess_type(tep)[0] or "application/octet-stream", open(tep, "rb").read())
    v = ThreadingHTTPServer(("127.0.0.1", cong), H); v.daemon_threads = True; threading.Thread(target=v.serve_forever, daemon=True).start(); return v
