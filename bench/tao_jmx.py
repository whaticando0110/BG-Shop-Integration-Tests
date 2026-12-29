"""Sinh cac tep kich ban JMeter. Bien moi truong LAN=1 hoac 2 chon cong may chu web."""
import os, sys
from xml.sax.saxutils import escape as X
D = os.path.dirname(os.path.abspath(__file__)); W = 8000 if os.environ.get("LAN", "1") == "1" else 8001
P = "demo-bg-shop"; R = f"projects/{P}/databases/(default)/documents"; F = f"/v1/{R}"
def sp(k, v): return f'<stringProp name="{k}">{X(str(v))}</stringProp>'
def http(ten, cong, duong, pp="GET", nd=None, con=""):
    a = f'<boolProp name="HTTPSampler.postBodyRaw">true</boolProp><elementProp name="HTTPsampler.Arguments" elementType="Arguments"><collectionProp name="Arguments.arguments"><elementProp name="" elementType="HTTPArgument"><boolProp name="HTTPArgument.always_encode">false</boolProp>{sp("Argument.value", nd)}{sp("Argument.metadata", "=")}</elementProp></collectionProp></elementProp>' if nd else '<elementProp name="HTTPsampler.Arguments" elementType="Arguments"><collectionProp name="Arguments.arguments"/></elementProp>'
    return f'<HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="{ten}">{sp("HTTPSampler.domain", "127.0.0.1")}{sp("HTTPSampler.port", cong)}{sp("HTTPSampler.protocol", "http")}{sp("HTTPSampler.path", duong)}{sp("HTTPSampler.method", pp)}<boolProp name="HTTPSampler.use_keepalive">true</boolProp>{a}</HTTPSamplerProxy><hashTree>{con}</hashTree>'
def ma(m="200"): return f'<ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="Ma phan hoi {m}"><collectionProp name="Asserion.test_strings">{sp("1", m)}</collectionProp>{sp("Assertion.test_field", "Assertion.response_code")}<intProp name="Assertion.test_type">8</intProp></ResponseAssertion><hashTree/>'
def lay(bien, jp): return f'<JSONPostProcessor guiclass="JSONPostProcessorGui" testclass="JSONPostProcessor" testname="Lay {bien}">{sp("JSONPostProcessor.referenceNames", bien)}{sp("JSONPostProcessor.jsonPathExprs", jp)}{sp("JSONPostProcessor.match_numbers", "1")}{sp("JSONPostProcessor.defaultValues", "THIEU")}</JSONPostProcessor><hashTree/>'
def js(ten, m, loai="JSR223PostProcessor"): return f'<{loai} guiclass="TestBeanGUI" testclass="{loai}" testname="{ten}">{sp("scriptLanguage", "groovy")}{sp("script", m)}{sp("cacheKey", "true")}</{loai}><hashTree/>'
NGHI = f'<ConstantTimer guiclass="ConstantTimerGui" testclass="ConstantTimer" testname="Nghi 1 giay">{sp("ConstantTimer.delay", 1000)}</ConstantTimer><hashTree/>'
def dk(h): return '<HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="Tieu de"><collectionProp name="HeaderManager.headers">' + "".join(f'<elementProp name="" elementType="Header">{sp("Header.name", a)}{sp("Header.value", b)}</elementProp>' for a, b in h) + '</collectionProp></HeaderManager><hashTree/>'
def tc(ten, con): return f'<TransactionController guiclass="TransactionControllerGui" testclass="TransactionController" testname="{ten}"><boolProp name="TransactionController.includeTimers">true</boolProp><boolProp name="TransactionController.parent">true</boolProp></TransactionController><hashTree>{con}</hashTree>'
def nhom(ten, than): return f'''<?xml version="1.0" encoding="UTF-8"?>
<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3"><hashTree><TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="BG_Shop {ten}"><elementProp name="TestPlan.user_defined_variables" elementType="Arguments"><collectionProp name="Arguments.arguments"/></elementProp></TestPlan><hashTree><ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="50 nguoi dung">{sp("ThreadGroup.on_sample_error", "continue")}<elementProp name="ThreadGroup.main_controller" elementType="LoopController"><boolProp name="LoopController.continue_forever">false</boolProp><intProp name="LoopController.loops">-1</intProp></elementProp>{sp("ThreadGroup.num_threads", 50)}{sp("ThreadGroup.ramp_time", 10)}<boolProp name="ThreadGroup.scheduler">true</boolProp>{sp("ThreadGroup.duration", 70)}{sp("ThreadGroup.delay", 0)}</ThreadGroup><hashTree>{than}</hashTree></hashTree></hashTree></jmeterTestPlan>'''
SI = "/identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=x"
BODY = '{"email":"tai${__threadNum}@bgshop.test","password":"abc123","returnSecureToken":true}'
CT = [("Content-Type", "application/json")]
def dn(ten, con=""): return http(ten, 19099, SI, "POST", BODY, ma() + con)
MOT = '<OnceOnlyController guiclass="OnceOnlyControllerGui" testclass="OnceOnlyController" testname="Dang nhap mot lan"/><hashTree>' + dn("Chuan bi dang nhap", dk(CT) + lay("tok", "$.idToken") + lay("uid", "$.localId")) + "</hashTree>"
BT = [("Content-Type", "application/json"), ("Authorization", "Bearer ${tok}")]
def item(sp_, ton="1"): return '{"arrayValue":{"values":[{"mapValue":{"fields":{"docId":{"stringValue":"' + sp_ + '"},"gia":{"integerValue":"100000"},"quantity":{"integerValue":"1"}}}}]}}'
def goi(than): return '<GenericController guiclass="LogicControllerGui" testclass="GenericController" testname="Luong nghiep vu"/><hashTree>' + than + "</hashTree>"
LAN2 = os.environ.get("LAN", "1") == "2"   # ban da sua doc them gio hang trong giao dich
def dat(sp_, ten):
    """Mo phong runTransaction cua Firebase Web SDK: doc ton kho, ghi san pham, don hang va gio trong mot lenh commit
    voi dieu kien ban ghi chua bi nguoi khac doi. Bi tranh chap thi cho roi lam lai, toi da 5 lan."""
    n = R
    ghi = '{"writes":[{"update":{"name":"' + n + "/products/" + sp_ + '","fields":{"so_luong_ton":{"integerValue":"${con}"},"trang_thai":{"stringValue":"con_hang"}}},"updateMask":{"fieldPaths":["so_luong_ton","trang_thai"]},"currentDocument":{"updateTime":"${luc}"}},{"update":{"name":"' + n + '/orders/${__UUID()}","fields":{"userId":{"stringValue":"${uid}"},"status":{"stringValue":"Chờ xác nhận"},"totalAmount":{"integerValue":"100000"},"items":' + item(sp_) + '}},"currentDocument":{"exists":false}},{"update":{"name":"' + n + '/carts/${uid}","fields":{"items":{"arrayValue":{}}}}' + (',"currentDocument":{${gio}}' if LAN2 else "") + '}]}'
    vong = http("Doc ton kho", 18080, F + ":batchGet", "POST", '{"documents":["' + n + "/products/" + sp_ + ('","' + n + '/carts/${uid}' if LAN2 else "") + '"]}', js("Tinh ton kho con lai", "try{ def ds=new groovy.json.JsonSlurper().parseText(prev.getResponseDataAsString()); def x=ds.find{ it.found?.name?.contains('/products/') }.found; def g=ds.find{ it.found?.name?.contains('/carts/') }; vars.put('gio', g ? '\"updateTime\":\"'+g.found.updateTime+'\"' : '\"exists\":false'); vars.put('con', String.valueOf((x.fields.so_luong_ton.integerValue as long)-1)); vars.put('luc', x.updateTime) }catch(e){ vars.put('con','-1'); vars.put('luc','') }")) + \
        http("Ghi giao dich", 18080, F + ":commit", "POST", ghi, js("Ghi nhan ket qua", "if(prev.getResponseCode()=='200') vars.put('ok','1') else { int k=(vars.get('thu') as int)+1; vars.put('thu', String.valueOf(k)); if(k<5) Thread.sleep((long)(1000*Math.pow(1.5,k-1)*(0.5+Math.random()))) }; prev.setSuccessful(true)"))
    w = f'<WhileController guiclass="WhileControllerGui" testclass="WhileController" testname="Thu lai toi da 5 lan">{sp("WhileController.condition", "${__groovy(vars.get(" + chr(39) + "ok" + chr(39) + ") != " + chr(39) + "1" + chr(39) + " && (vars.get(" + chr(39) + "thu" + chr(39) + ") as int) < 5)}")}</WhileController><hashTree>{vong}</hashTree>'
    dau = '<JSR223Sampler guiclass="TestBeanGUI" testclass="JSR223Sampler" testname="Dat lai bien">' + sp("scriptLanguage", "groovy") + sp("script", "vars.put('ok','0');vars.put('thu','0');SampleResult.setIgnore()") + sp("cacheKey", "true") + "</JSR223Sampler><hashTree/>"
    cuoi = '<JSR223Sampler guiclass="TestBeanGUI" testclass="JSR223Sampler" testname="Kiem tra">' + sp("scriptLanguage", "groovy") + sp("script", "SampleResult.setSuccessful(vars.get('ok')=='1')") + sp("cacheKey", "true") + "</JSR223Sampler><hashTree/>"
    nghi = '<TestAction guiclass="TestActionGui" testclass="TestAction" testname="Nghi 1 giay"><intProp name="ActionProcessor.action">1</intProp><intProp name="ActionProcessor.target">0</intProp>' + sp("ActionProcessor.duration", 1000) + "</TestAction><hashTree/>"
    return MOT + goi(dk(BT) + dau + tc(ten, w + cuoi) + nghi)
K = {
 "PT01": NGHI + http("PT01 Tai trang chu", W, "/Select/Select_UI.php?page=1", con=ma()),
 "PT02": NGHI + http("PT02 Doc danh sach san pham", 18080, F + "/products?pageSize=47", con=ma()),
 "PT03": NGHI + http("PT03 Tai anh san pham", W, "/images/Here_to_slay.png", con=ma()),
 "PT04": NGHI + dk(CT) + dn("PT04 Dang nhap"),
 "PT05": MOT + goi(dk(BT) + NGHI + http("PT05 Them vao gio hang", 18080, F + "/carts/${uid}", "PATCH", '{"fields":{"items":' + item("1") + "}}", ma())),
 "PT06": dat("t${__threadNum}", "PT06 Dat hang, moi khach mot san pham"),
 "PT07": dat("t1", "PT07 Dat hang, cung mot san pham"),
}
for k, t in K.items(): open(f"{D}/{k}.jmx", "w", encoding="utf8").write(nhom(k, t))
