import json,gzip,struct,sys,glob,collections
def segs(y,s,I=None):
    I=I or json.load(open(f'b/i{y}.json'))[s];raw=open(f'b/{s}{y}.bin','rb').read();o=I['d']
    for e in I['s']:
        b=gzip.decompress(raw[o:o+e[6]]);o+=e[6];l=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+l]);p=4+l;V=[]
        for c in h['c']:
            a=[]
            for i in range(h['n']):
                v=s_=0
                while 1:
                    x=b[p];p+=1;v+=(x&127)<<s_;s_+=7
                    if x<128:break
                a.append(v)
            V.append(a)
        yield e,h,V
if __name__=='__main__':
    for y in sys.argv[1:]:
        J=json.load(open(f'b/i{y}.json'))
        for s in J:
            if s=='pic' or J[s].get('t'):continue
            D=S=R=0;ex=''
            for e,h,V in segs(y,s,J[s]):
                T=list(zip(*V)) if V else []
                # the same votes under the same number twice = one booth counted twice
                c=collections.Counter((str(h['b'][i]),T[i]) for i in range(h['n']) if sum(T[i])>50);d=sum(v-1 for v in c.values() if v>1);D+=d
                r=collections.Counter(T[i] for i in range(h['n']) if sum(T[i])>50);q=sum(v-1 for v in r.values() if v>1);R+=q
                if q and not ex:ex=(e[0],q,h['n'],[(h['b'][i],h['m'][i] if h.get('m') else '') for i in range(h['n']) if r[T[i]]>1][:4])
                S+=q>0
            if R:print(y,s,'same number+votes',D,'same votes',R,'seats',S,ex)
