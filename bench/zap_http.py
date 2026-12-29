"""Check six known local pages per version through a private ZAP proxy."""
import http.client, json, os, secrets, subprocess, time, tempfile
from pathlib import Path
from urllib.parse import urlencode

port = 18099
root = Path(__file__).resolve().parents[1] / 'results'
root.mkdir(exist_ok=True)
key = secrets.token_hex(24)
pages = ['Select/Select_UI.php?page=1','Login/Login_UI.php',
         'Select_detail/Product_detail_UI.php?ma_san_pham=1&page=1',
         'Cart/Cart_UI.php','Profile/Profile_UI.php','Admin/Product_admin.php']

def api(path, **params):
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=8)
    try:
        conn.request('GET','/JSON/'+path+'/?'+urlencode(params),headers={'X-ZAP-API-Key':key})
        res = conn.getresponse()
        payload = json.loads(res.read())
        if res.status!=200 or 'code' in payload: raise RuntimeError((path,res.status,payload))
        return payload
    finally:
        conn.close()

def observe(server,page):
    url = f'http://127.0.0.1:{server}/{page}'
    con = http.client.HTTPConnection('127.0.0.1',port,timeout=20)
    try:
        con.request('GET',url,headers={'Host':f'127.0.0.1:{server}','Connection':'close'})
        response = con.getresponse()
        body = response.read()
        return dict(page=page,status=response.status,html='text/html' in response.getheader('Content-Type',''),
                    bytes=len(body),cache=response.getheader('Cache-Control',''),pragma=response.getheader('Pragma',''))
    finally:
        con.close()

def main():
    jar=Path(os.environ['ZAP_JAR']).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix='bg-zap-') as home, open(root/'zap-run.log','w',encoding='utf8') as log:
        proc=subprocess.Popen([os.environ.get('ZAP_JAVA','java'),'-Xmx512m','-jar',str(jar),'-daemon','-silent','-dir',home,
            '-host','127.0.0.1','-port',str(port),'-config','api.key='+key,'-config','pscan.scanOnlyInScope=true'],
            cwd=jar.parent,stdout=log,stderr=subprocess.STDOUT)
        try:
            for attempt in range(110):
                if proc.poll() is not None: raise RuntimeError('ZAP startup failed')
                try:
                    version=api('core/view/version')['version']
                    break
                except (OSError,ValueError):time.sleep(1)
            else:raise TimeoutError('ZAP did not start')
            api('pscan/action/disableAllScanners')
            data={'version':version,'mode':'local proxy, GET only, scanners disabled'}
            for server in [8000,8001]:
                rows=[observe(server,page) for page in pages]
                time.sleep(1)
                total=int(api('core/view/numberOfMessages',baseurl=f'http://127.0.0.1:{server}/')['numberOfMessages'])
                if total<len(rows):raise RuntimeError(('Missing history',server,total))
                data[str(server)]=dict(history=total,responses=rows)
                print(server,total,[(x['status'],x['cache']) for x in rows])
            (root/'zap-http.json').write_text(json.dumps(data,indent=2),encoding='utf8')
        finally:
            if proc.poll() is None:
                try:
                    api('core/action/shutdown')
                    proc.wait(timeout=20)
                except Exception:
                    proc.terminate()
                    proc.wait(timeout=10)

if __name__=='__main__':main()
