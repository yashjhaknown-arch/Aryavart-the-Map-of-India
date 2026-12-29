# climb the chain of issuers of a site and write bundle + intermediates → ca/<host>.pem (roots only from the bundle)
import sys,ssl,re,subprocess,urllib.request;sys.path.insert(0,'work/n75/code')
from chain import s_client,B,D
for h in sys.argv[1:]:
    o=s_client(h);pem=o[o.index('-----BEGIN CERT'):o.index('-----END CERT')+25];X=[];
    for _ in range(4):
        a=subprocess.run(['openssl','x509','-noout','-subject','-issuer','-ext','authorityInfoAccess'],input=pem.encode(),capture_output=True).stdout.decode();print(h,'|',' '.join(a.split())[:230]);u=re.search(r'CA Issuers - URI:(\S+)',a)
        if not u:break
        with urllib.request.urlopen(urllib.request.Request(u[1],headers={'User-Agent':'atlas-data-check/1.0'}),timeout=25) as f:der=f.read(200000)
        if der[:5]==b'-----':pem=der.decode()
        elif b'\x06\x09\x2a\x86\x48\x86\xf7\x0d\x01\x07\x02' in der[:40]:pem=subprocess.run(['openssl','pkcs7','-inform','DER','-print_certs'],input=der,capture_output=True).stdout.decode();pem=pem[pem.index('-----BEGIN'):pem.index('-----END')+25]
        else:pem=ssl.DER_cert_to_PEM_cert(der)
        X.append(pem);f=D+h+'.pem';open(f,'w').write(open(B).read()+'\n'+'\n'.join(X));w=re.search(r'Verify return code: (\d+) \(([^)]*)',s_client(h,f))
        if w and w[1]=='0':print('  ',h,'whole chain ok after',len(X));break
