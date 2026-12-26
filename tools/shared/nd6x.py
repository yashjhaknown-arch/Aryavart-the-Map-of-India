# other spellings of district names in the register
import re,difflib,collections as C
AL={('cg','korea'):'koriya',('ts','bhadradri'):'bhadradrikothagudem',('ts','badhrachalam'):'bhadradrikothagudem',('ts','komarambheem'):'kumurambheemasifabad',('ts','rajanna'):'rajannasircilla',('ts','sircilla'):'rajannasircilla',('ts','gadwal'):'jogulambagadwal',('ts','jayashankar'):'jayashankarbhupalpally',('od','bauda'):'boudh',('tn','uthagamandalam'):'nilgiris',('mp','narmadapuram'):'narmadapuram',('mh','osmanabad'):'dharashiv',('mh','aurangabad'):'chhatrapatisambhajinagar',('mh','ahmednagar'):'ahilyanagar',('mh','ahmadnagar'):'ahilyanagar',('gj','kachchh'):'kutch',('mh','bid'):'beed',('mh','raigarh'):'raigad',('mp','westnimar'):'khargone',('mp','eastnimar'):'khandwa',('mp','hoshangabad'):'narmadapuram',('gj','sabarkantha'):'sabarkantha',('ap','ysr'):'ysrkadapa',('up','allahabad'):'prayagraj',('ka','belgaum'):'belagavi',('ka','gulbarga'):'kalaburagi',('ka','bellary'):'ballari',('ka','mysore'):'mysuru',('ka','bijapur'):'vijayapura'}
nn=lambda s:re.sub(r'[^a-z]','',(s or '').lower())
def maker(PP):
    DS=C.defaultdict(list);ch={}
    for k,p in enumerate(PP):DS[p['i'].split('-')[1]].append((nn(p['n']),k))
    def fd(s,n):
        if not n:return None
        key=(s,n)
        if key not in ch:
            a=nn(n);a=AL.get((s,a),a);m=[(difflib.SequenceMatcher(None,a,b).ratio()+(.2 if a and (b in a or a in b) else 0),k) for b,k in DS[s]];m=max(m) if m else(0,None);ch[key]=m[1] if m[0]>=.75 else None
        return ch[key]
    return fd
