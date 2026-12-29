"""Kiem thu tich hop tang mo dun: goi thang ham JavaScript cua he thong voi Firebase SDK that va bo gia lap.
Khong dung giao dien. Trong tam: du lieu nhieu collection, tinh nguyen tu, dong bo va tranh chap dong thoi."""
import os, threading, fire, pytest
from conftest import GOC, LUAT
def gio(uid): return (fire.get(f"carts/{uid}") or {}).get("items", [])
def ton(m): return fire.get(f"products/{m}")["so_luong_ton"]
def cung_luc(*fs):
    g = threading.Barrier(len(fs)); kq = [None] * len(fs)
    def r(i, f): g.wait(); kq[i] = f()
    T = [threading.Thread(target=r, args=(i, f)) for i, f in enumerate(fs)]; [t.start() for t in T]; [t.join() for t in T]; return kq
DK = "const m=await import('/real/Login/Login.js');return (await m.registerUser({email:'mai@bgshop.test',password:'abc123',ten_kh:'Lê Mai',dien_thoai:'0912345678',dia_chi:'Hà Nội'})).uid"
def test_IT01_dang_ky_tao_tai_khoan_va_ho_so(b, u):
    b.mo("Login/Login_UI.php"); r = b.ajs(DK); uid = [a["localId"] for a in fire.accounts() if a["email"] == "mai@bgshop.test"][0]; p = fire.get(f"users/{uid}"); assert r["ok"] == uid and p["role"] == "customer" and p["ten_kh"] == "Lê Mai"
def test_IT02_dang_ky_khi_kho_users_tu_choi(b, u):
    t = os.path.join(GOC,"results","khoa.rules"); open(t, "w").write("rules_version='2';service cloud.firestore{match /databases/{d}/documents{match /{x=**}{allow read:if true;allow write:if false;}}}")
    try: fire.luat(t); b.mo("Login/Login_UI.php"); r = b.ajs(DK)
    finally: fire.luat(LUAT)
    assert "loi" in r; n = len(fire.accounts()); assert n == 3, "Hồ sơ không được tạo nhưng tài khoản vẫn còn trong Authentication"
def test_IT03_vai_tro_doc_tu_users(b, u): assert b.vao("admin") == "admin"
def test_IT04_ghep_products_voi_thuong_hieu(b, u):
    fire.put("products/1", {"ten_thuong_hieu": ""}, merge=True); b.mo("Select/Select_UI.php"); r = b.ajs("const m=await import('/real/Select/Select.js');await m.initProducts();return JSON.parse(sessionStorage.getItem('bg_shop_products_cache_v1')).find(x=>x.ma_san_pham===1).ten_thuong_hieu"); assert r.get("ok") == "Asmodee"
def test_IT05_dong_bo_gia_giua_products_va_bo_nho_dem(b, u):
    c = "const m=await import('/real/Select/Select.js');await m.initProducts();return document.getElementById('productContainer').textContent"
    b.mo("Select/Select_UI.php"); b.ajs(c); fire.put("products/1", {"gia": 3000000}, merge=True); b.mo("Select/Select_UI.php"); r = b.ajs(c)["ok"]; assert "3.000.000₫" in r, "Trang nạp lại vẫn dùng giá cũ 2.489.000₫"
def test_IT06_them_gio_lay_du_lieu_tu_products(b, u):
    b.vao(); b.spham(1); b.them(2); g = gio(u["khach1"]); assert len(g) == 1 and (g[0]["ma_san_pham"], g[0]["gia"], g[0]["quantity"]) == (1, 2489000, 2)
def test_IT07_them_trung_san_pham_cong_don(b, u): b.cart(u["khach1"], [(1, 3)]); b.vao(); b.spham(1); b.them(2); g = gio(u["khach1"]); assert len(g) == 1 and g[0]["quantity"] == 5
def test_IT08_cong_don_vuot_ton_kho(b, u): b.cart(u["khach1"], [(1, 9)]); b.vao(); b.spham(1); r = b.them(2); assert "vượt quá tồn kho" in r["ok"] and gio(u["khach1"])[0]["quantity"] == 9
def test_IT09_hai_the_cung_them_vao_mot_gio(mk, u):
    a, c = mk(), mk(); a.vao(); c.vao(); a.spham(1); c.spham(2); mat = 0
    for i in range(10):
        fire.put(f"carts/{u['khach1']}", {"items": []}); cung_luc(lambda: a.them(1), lambda: c.them(1)); mat += len(gio(u["khach1"])) != 2
    assert mat == 0, f"Mất một sản phẩm ở {mat} trên 10 lượt thêm đồng thời"
def test_IT10_dat_hang_dong_bo_ba_collection(b, u):
    b.cart(u["khach1"], [(1, 2), (2, 1)]); b.vao(); b.gio(2); m = b.dat(); o = list(fire.ls("orders").values())
    assert "thành công" in m and len(o) == 1 and o[0]["userId"] == u["khach1"] and o[0]["totalAmount"] == 5978000 and o[0]["status"] == "Chờ xác nhận" and (ton(1), ton(2)) == (8, 9) and gio(u["khach1"]) == []
def test_IT11_thieu_mot_mat_hang_hoan_tac_tat_ca(b, u):
    b.cart(u["khach1"], [(1, 2), (2, 5)]); b.vao(); b.gio(2); fire.put("products/2", {"so_luong_ton": 3}, merge=True); m = b.dat(); assert "chỉ còn 3" in m and fire.ls("orders") == {} and (ton(1), ton(2)) == (10, 3) and len(gio(u["khach1"])) == 2
def test_IT12_hai_khach_tranh_san_pham_cuoi(mk, u):
    fire.put("products/1", {"so_luong_ton": 1}, merge=True); bs = []
    for k in ("khach1", "khach2"): b = mk(); b.cart(u[k], [(1, 1)]); b.vao(k); b.gio(1); bs.append(b)
    r = cung_luc(*[b.dat for b in bs]); assert sum("thành công" in x for x in r) == 1 and len(fire.ls("orders")) == 1 and ton(1) == 0
def test_IT13_mot_khach_dat_hai_lan_dong_thoi(mk, u):
    bs = [mk(), mk()]; bs[0].cart(u["khach1"], [(1, 2)])
    for b_ in bs: b_.vao(); b_.gio(1)
    cung_luc(*[x.dat for x in bs]); n = len(fire.ls("orders")); assert n == 1 and ton(1) == 8, f"Một giỏ hàng tạo ra {n} đơn, tồn kho còn {ton(1)}"
def test_IT14_mua_het_ton_kho(b, u): b.cart(u["khach1"], [(1, 10)]); b.vao(); b.gio(1); b.dat(); p = fire.get("products/1"); assert p["so_luong_ton"] == 0 and p["trang_thai"] == "het_hang"
def test_IT15_gia_doi_khi_hang_dang_trong_gio(b, u):
    b.cart(u["khach1"], [(1, 1)]); b.vao(); b.gio(1); fire.put("products/1", {"gia": 3000000}, merge=True); m = b.dat()
    if not fire.ls("orders"): assert "Giá sản phẩm đã thay đổi" in m; b.dat()
    o = list(fire.ls("orders").values()); assert len(o) == 1 and o[0]["totalAmount"] == 3000000, f"Đơn hàng ghi {o[0]['totalAmount']}, giá hiện hành là 3000000"
def test_IT16_san_pham_bi_xoa_khi_dang_trong_gio(b, u): b.cart(u["khach1"], [(1, 1)]); b.vao(); b.gio(1); fire.rm("products/1"); m = b.dat(); assert "không còn tồn tại" in m and fire.ls("orders") == {} and len(gio(u["khach1"])) == 1
def test_IT17_so_luong_le_ghi_san_trong_carts(b, u): b.cart(u["khach1"], [(1, 1.5)]); b.vao(); b.gio(1); m = b.dat(); assert "không hợp lệ" in m and fire.ls("orders") == {} and ton(1) == 10
QT = "window.confirm=()=>true;window.alert=()=>{};await import('/real/Admin/admin.js');const cho=async f=>{for(let i=0;i<300;i++){if(f())return;await new Promise(r=>setTimeout(r,25))}throw new Error('Qua thoi gian cho')};await cho(()=>document.querySelectorAll('#productTableBody tr').length>5);document.getElementById('tabOrders').click();await cho(()=>document.querySelector('.status-select'));const s=document.querySelector('.status-select');for(const v of A[0]){s.value=v;document.querySelector('.btn-save-order').click();await new Promise(r=>setTimeout(r,900))}return document.getElementById('adminMsg').textContent"
def don(b, u, ds): b.cart(u["khach1"], ds); b.vao(); b.gio(len(ds)); b.dat()
def test_IT18_trang_thai_don_dong_bo_sang_ho_so(mk, u):
    c = mk(); don(c, u, [(3, 1)]); a = mk(); a.vao("admin"); a.mo("Admin/Product_admin.php"); r = a.ajs(QT, ["Đang chuẩn bị giao"]); assert "ok" in r, r
    c.mo("Profile/Profile_UI.php"); r = c.ajs("const m=await import('/real/Profile/Profile.js');for(let i=0;i<200&&!m._user();i++)await new Promise(r=>setTimeout(r,25));await m.loadOrders();return document.querySelector('.order-status').textContent"); assert r.get("ok") == "Đang chuẩn bị giao"
def test_IT19_huy_don_hoan_ton_kho_moi_san_pham(mk, u):
    c = mk(); don(c, u, [(1, 2), (2, 1)]); assert (ton(1), ton(2)) == (8, 9); a = mk(); a.vao("admin"); a.mo("Admin/Product_admin.php"); a.ajs(QT, ["Đã hủy"]); assert list(fire.ls("orders").values())[0]["status"] == "Đã hủy" and (ton(1), ton(2)) == (10, 10), f"Tồn kho sau khi hủy là {ton(1)} và {ton(2)}, mong đợi 10 và 10"
def huy_tu(mk, u, tu):
    c = mk(); don(c, u, [(1, 2)]); o = next(iter(fire.ls("orders"))); fire.put(f"orders/{o}", {"status": tu}, merge=True); a = mk(); a.vao("admin"); a.mo("Admin/Product_admin.php"); a.ajs(QT, ["Đã hủy"]); assert fire.get(f"orders/{o}")["status"] == "Đã hủy" and ton(1) == 10, f"Tồn kho sau khi hủy là {ton(1)}, mong đợi 10"
def test_IT20_huy_don_dang_chuan_bi_giao(mk, u): huy_tu(mk, u, "Đang chuẩn bị giao")
def test_IT21_huy_don_dang_giao(mk, u): huy_tu(mk, u, "Đang giao")
