"""Do do bao phu cau lenh va nhanh cua tung ham tu du lieu V8 do Selenium lay qua Chrome DevTools Protocol.
Nhanh duoc dem gom: hai phia cua if (ke ca phia khong co else), hai phia cua phep ba ngoi,
tung case cua switch, ve phai cua && || ?? va khoi catch."""
import tree_sitter_javascript as J
from tree_sitter import Language, Parser
PS = Parser(Language(J.language()))
class Tep:
    def __init__(s, ma):
        b = ma.encode(); s.b = b; s.cay = PS.parse(b).root_node; s.dem = {}
        s.ky = lambda o: len(b[:o].decode())
    def ham(s, ten):
        def di(n):
            if n.type == "function_declaration" and n.child_by_field_name("name").text.decode() == ten: return n
            for c in n.children:
                r = di(c)
                if r: return r
        return di(s.cay)
    def nhanh(s, n):
        o = []
        def di(x):
            f = x.child_by_field_name
            if x.type == "if_statement":
                a, b = f("consequence"), f("alternative"); o.append(("nut", a)); o.append(("nut", b.named_children[0]) if b else ("khong", x, a))
            elif x.type == "ternary_expression": o.extend([("nut", f("consequence")), ("nut", f("alternative"))])
            elif x.type == "binary_expression" and f("operator").type in ("&&", "||", "??"): o.append(("nut", f("right")))
            elif x.type in ("switch_case", "switch_default"): o.append(("nut", x))
            elif x.type == "catch_clause": o.append(("nut", f("body")))
            for c in x.children: di(c)
        di(n); return o
    def cau(s, n):
        o = []
        def di(x):
            if x != n and x.type.endswith(("_statement", "_declaration")) and x.type not in ("statement_block",): o.append(x)
            for c in x.children: di(c)
        di(n); return o
def dem(kv, vt):
    """So lan chay tai vi tri vt: lay khoang nho nhat chua vi tri do"""
    tot = None
    for f in kv:
        for r in f["ranges"]:
            if r["startOffset"] <= vt < r["endOffset"]:
                d = r["endOffset"] - r["startOffset"]
                if tot is None or d <= tot[0]: tot = (d, r["count"])
    return tot[1] if tot else 0
def do_phu(tep, ten, cac_lan):
    n = tep.ham(ten); N, C = tep.nhanh(n), tep.cau(n); k = tep.ky
    def chay(b):
        for kv in cac_lan:
            if b[0] == "nut":
                if dem(kv, k(b[1].start_byte)) > 0: return True
            elif dem(kv, k(b[1].start_byte)) > dem(kv, k(b[2].start_byte)): return True
        return False
    thieu = [(b[1].start_point[0] + 1, b[1].text.decode()[:50]) for b in N if not chay(b)]
    return dict(cau=sum(any(dem(kv, k(c.start_byte)) > 0 for kv in cac_lan) for c in C), tcau=len(C), nhanh=len(N) - len(thieu), tnhanh=len(N), thieu=thieu)
