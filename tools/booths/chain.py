# which sites fail only because they leave out the intermediate certificate: fetch it from the issuer's own address and check the whole chain
import sys,ssl,socket,os,re,subprocess,base64,urllib.request,concurrent.futures as cf
D='work/n75/ca/';os.makedirs(D,exist_ok=True);B=os.environ.get('SSL_CERT_FILE') or 'ca-bundle.crt'
P=re.sub(r'^https?://','',os.environ['HTTPS_PROXY']).rstrip('/').split('@')[-1]
def s_client(h,ca=None):
    c=['openssl','s_client','-proxy',P,'-connect',h+':443','-servername',h,'-CAfile',ca or B,'-verify_hostname',h]
    try:r=subprocess.run(c,stdin=subprocess.DEVNULL,capture_output=True,timeout=25);return (r.stdout+r.stderr).decode('utf-8','replace')
    except subprocess.TimeoutExpired:return 'timeout'
def one(h):
    o=s_client(h);v=re.search(r'Verify return code: (\d+) \(([^)]*)',o)
    if not v or 'BEGIN CERTIFICATE' not in o:return h,'no connection',(re.search(r'(?i)(reset|refused|timeout|errno=\d+|50\d [A-Z][^\r\n]*|unexpected eof[^\r\n]*)',o) or ['?'])[0]
    if v[1]=='0':return h,'ok',''
    pem=o[o.index('-----BEGIN CERT'):o.index('-----END CERT')+25];a=subprocess.run(['openssl','x509','-noout','-ext','authorityInfoAccess'],input=pem.encode(),capture_output=True).stdout.decode();u=re.search(r'CA Issuers - URI:(\S+)',a)
    if v[1] not in('20','21') or not u:return h,'certificate',v[2]
    try:
        with urllib.request.urlopen(urllib.request.Request(u[1],headers={'User-Agent':'atlas-data-check/1.0'}),timeout=25) as f:der=f.read(100000)
        inter=der.decode() if der[:5]==b'-----' else ssl.DER_cert_to_PEM_cert(der)
    except Exception as e:return h,'issuer not reached',u[1]+' '+str(e)[:50]
    f=D+h+'.pem';open(f,'w').write(open(B).read()+'\n'+inter);w=re.search(r'Verify return code: (\d+) \(([^)]*)',s_client(h,f));return h,'whole chain '+('ok' if w and w[1]=='0' else 'not ok: '+(w[2] if w else '?')),u[1]
if __name__=='__main__':
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(one,sys.argv[1:]):print(*r,sep=' | ',flush=True)
