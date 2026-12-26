# Hindi / Marathi word -> English spelling: is a given spelling possible, and what should it be?
import re,unicodedata
NQ='\u093c'
C0=dict(zip('कखगघचछजझटठडढतथदधपफबभमरलवशषसळ','k k g g c c j j t t d d t t d d p p b b m r l v s s s l'.split()))
MT='ािीुूृेैोौॅॉ'
def fix(w):
    w=unicodedata.normalize('NFC',w).replace('\u200d','').replace('\u200c','')
    w=re.sub('^([िेैु])([क-ह])(?!['+MT+'])',r'\2\1',w)              # ेदवी -> देवी
    w=re.sub('^र\u094d([क-ह])\u094d(?=[क-ह])','\\1र\u094d',w)     # र्ध्मनाथ -> धर्मनाथ
    w=re.sub('^र\u094d([क-ह])','\\1र\u094d',w) if re.match('^र\u094d[क-ह](?!['+MT+'])',w) and 0 else w
    w=re.sub('ध\u094d(?=[कगचजटडतदनपबमलसह])','ध',w)                    # ध्नंजय -> धनंजय
    w=re.sub('पिफ','फि',w);w=re.sub('पफ','फ',w)                          # मुसापिफर -> मुसाफिर
    w=re.sub('ाॅ(?=ं)','ा',w);w=re.sub('^(च|ग|म|जह|प|स|श|क)ाॅ(?=[दवझगचडंईति])',r'\1ाँ',w);w=w.replace('ाॅ','ॉ')
    w=w.replace('ॅा','ाँ').replace('ँा','ाँ').replace('ांे','ो').replace('आे','ओ').replace('आै','औ').replace('अो','ओ').replace('अौ','औ').replace('एै','ऐ').replace('ड़ड़','ड्ड').replace('ड़ड','ड्ड').replace('ड़्ड','ड्ड')
    w=re.sub('^ङ','ड',w);w=re.sub('^(ड|ढ)\u093c',r'\1',w)
    w=re.sub('ॅ$','ँ',w);w=w.replace('ं'+'ॅ','ं').replace('ॅ'+'ं','ं')
    w=re.sub('िे|ेि','ि',w);w=re.sub('ीे|ेी','ी',w);w=re.sub('ेा|ाे','ो',w);w=re.sub('ा(?=[िीुू])','',w);w=w.replace('ाै','ौ');w=re.sub('([ंँ])([ािीुूेैोौ])',r'\2\1',w)
    w=re.sub('(['+MT+'\u0902\u0901])\\1+',r'\1',w);w=re.sub('कुवं','कुंव',w);w=re.sub('निरजं','निरंज',w);w=re.sub('भवं','भंव',w)
    return w
def pat(w):
    w=unicodedata.normalize('NFD',fix(w));o=[];v=[];i=0
    w=w.replace('ज\u094dञ','\x02').replace('\u0902ह','\x04').replace('\u0901ह','\x04').replace('क\u094dष','\x03')
    while i<len(w):
        c=w[i];n=w[i+1] if i+1<len(w) else ''
        if c in C0:
            if c in'डढ' and n==NQ:o.append('[rd]');i+=1
            elif c=='व':o.append('[vb]?')
            elif c=='म':o.append('m')
            else:o.append(C0[c])
        elif c in'नण':o.append('n')
        elif c in'ङञ\u0902\u0901':o.append('[nm]?')
        elif c=='\x04':o.append('ng?')
        elif c=='\x02':o.append('(?:g|gn|jn|j|dn)')
        elif c=='\x03':o.append('(?:ks|c|s|k|kc)')
        elif c in'ऋ\u0943':o.append('r')
        if c in'िीइई':v.append('i')
        elif c in'ुूउऊ':v.append('u')
        elif c in'ेएॅ':v.append('e')
        elif c in'ैऐ':v.append('E')
        elif c in'ोओौऔॉऑ':v.append('o')
        elif c in'ाआ':v.append('a')
        i+=1
    r=[]
    for x in o:
        if r and r[-1]==x and len(x)==1:continue
        r.append(x)
    return''.join(r),v
def lat(s):
    s=re.sub('[^a-z]','',s.lower())
    for a,b in(('chh','C'),('ch','C'),('sh','s'),('kh','k'),('gh','g'),('th','t'),('dh','d'),('bh','b'),('jh','j'),('ph','p'),('rh','r'),('x','ks'),('q','k'),('w','v'),('z','j'),('f','p'),('c','k'),('C','c')):s=s.replace(a,b)
    k=re.sub('[aeiouyh]','',s);return re.sub(r'(.)\1+',r'\1',k)
VC=dict(i='[iey]',u='[uo]',e='[eiya]',E='[aeiy]',o='[oua]',a='a')
def good(w,l):
    if not re.search('[\u0900-\u097f]',w):return True
    if not l:return False
    p,v=pat(w);k=lat(l);
    if not re.fullmatch(p,k):
        q=re.sub(r'\?',"",p)
        # doubled letters across an optional one
        if not re.fullmatch(re.sub(r'(\w)(\[\w+\]\?)\1',r'\1(?:\2\1)?',p),k):return False
    if re.search('c(?!h)',l.lower()) and not re.search('[चछ]|क\u094dष',w):return False
    a=l.lower().replace('ee','i').replace('oo','u');return bool(re.search('.*'.join(VC[x] for x in v),a)) if v else True
CO=dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ','k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h l'.split()))
VO=dict(zip('अआइईउऊऋएऐओऔऑऍ','a a i i u u ri e ai o au o e'.split()));MA=dict(zip('ािीुूृेैोौॉॅ','a i i u u ri e ai o au o e'.split()))
FX={'कुंवर':'kunwar','कुँवर':'kunwar','कुअंर':'kunar','भंवर':'bhanwar','भँवर':'bhanwar','फातिमा':'fatima','आफरीन':'afrin','राईस':'rais','रईस':'rais','यादव':'yadav','देवी':'devi','पाण्डेय':'pandey','पांडेय':'pandey','चौबे':'chaubey','दुबे':'dubey','राय':'rai','शाह':'shah','गाँव':'gaon','गांव':'gaon','टोला':'tola','जहाँगीर':'jahangir','कांग्रेस':'congress','अन्य':'anya','गुड्डू':'guddu','गुड्डु':'guddu','बॉबी':'bobby','डॉली':'dolly','सिंह':'singh','सिह':'singh','सिहं':'singh','िसंह':'singh','सिंंह':'singh','सिेंह':'singh','शिंह':'singh','उर्फ':'urf','ज्ञान':'gyan','कलक्टर':'collector','कलेक्टर':'collector','प्रिंस':'prince','मैनेजर':'manager','अमेरिका':'america','डाक्टर':'doctor','डॉक्टर':'doctor','मास्टर':'master','नूर':'noor','कैसर':'kaisar','कैस':'kais','आसिफ':'asif','रिंकु':'rinku','रिंकू':'rinku','पिंकी':'pinki','प्रिंसी':'princy','विक्टर':'victor','जाको':'jako','मेजर':'major','कैप्टन':'captain','सूबेदार':'subedar','थानेदार':'thanedar','फौजदार':'faujdar'}
def new(w):
    w=fix(w);b=unicodedata.normalize('NFD',w).replace(NQ,'')
    if b in FX:return FX[b]
    s=unicodedata.normalize('NFD',w);S=[];i=0;n=len(s)     # syllables: [consonants, vowel, nasal]; vowel None = no vowel sign (inherent)
    while i<n:
        c=s[i]
        if c in CO:
            k=CO[c];i+=1
            if i<n and s[i]==NQ:k={'k':'q','kh':'kh','g':'g','j':'z','ph':'f','d':'r','dh':'rh'}.get(k,k);i+=1
            if c=='ज' and s[i:i+2]=='\u094dञ':k='gy';i+=2
            if i<n and s[i]=='\u094d':S.append([k,'',0]);i+=1;continue
            if i<n and s[i] in MA:S.append([k,MA[s[i]],0]);i+=1
            else:S.append([k,None,0])
        elif c in VO:S.append(['',VO[c],0]);i+=1
        elif c in'\u0902\u0901':
            if S:S[-1][2]=1
            i+=1
        elif c in MA:
            if S and S[-1][1] in(None,''):S[-1][1]=MA[c]
            i+=1
        elif c.isalnum() and ord(c)<128:S.append([c.lower(),'',0]);i+=1
        else:i+=1
    T=[]
    for x in S:                       # join half consonants to the next syllable
        x=[x[0],x[1],x[2],x[1] is None]
        if T and T[-1][1]=='' and not T[-1][2]:T[-1][0]+=x[0];T[-1][1:]=x[1:]
        elif len(T)==1 and T[0][3] and x[0]=='' and x[1] and x[1][0] in'iue':T[0][1]='a';T[0][3]=False;T.append(x)   # sa + id
        elif T and T[-1][3] and x[0]=='' and x[1]:T[-1][1]=x[1];T[-1][2:]=[x[2],False]   # ram + asre
        else:T.append(x)
    m=len(T)
    for x in T:
        if x[1] is None:x[1]='a'
    one=lambda c:len(c.replace('h',''))<=1
    if m>1 and T[-1][3] and not T[-1][2]:                      # the last a is silent, except after two joined consonants
        if one(T[-1][0]) or not re.search('(?:[^aeiou])[ryvn]$|ksh$|gy$',T[-1][0]):T[-1][1]=''
    j=m-2
    while j>0:                         # a short a between two spoken syllables is silent, counted from the end
        x,q,z=T[j],T[j-1],T[j+1]
        if x[3] and x[1]=='a' and not x[2] and one(x[0]) and z[1] and q[1] and one(z[0]):
            end=j+1==m-1 and z[1] in('i','a') and x[0]+z[0] in('vt','mt','pt','kl','mn','jn') and z[1]=='i'
            pq=T[j-2] if j>1 else None
            if end or (q[3] and q[1]=='a' and not q[2] and one(q[0]) and pq and (pq[1] in('i','u','e','ai','o','au') or (pq[1]=='a' and not pq[3]) or pq[2])):
                if q[3] and q[1]=='a' and not q[2] and one(q[0]) and pq and pq[1]:q[1]='';j-=1
            else:x[1]='';j-=1
        j-=1
    return''.join(x[0]+x[1]+('n' if x[2] else '') for x in T)
if __name__=='__main__' and len(__import__('sys').argv)<2:
    for w in'नाथ बाल आसिफ कैलास केश ज्ञानचन्द लक्ष्मीशंकर रिंकु उर्फ़ सिंह कुमारी मनोज विजयकुमार राजेन्द्र रामप्रसाद सरोज फूलमती शिवनारायण कृष्णा धर्मेन्द्र महेश्वर कमलेश सत्यनारायण ब्रह्मदेव अवधेश शकुन्तला गुप्ता चौधरी यादव विश्वकर्मा सुशील अफ़शाना सन्जेव चन्द्रभान रामआसरे हरिशचन्द्र इन्द्रावती गायत्री महेन्द्र मौर्य चतुर्वेदी'.split():print(w,new(w),end=' | ')
    print();print([ (w,l,good(w,l)) for w,l in(('नाथ','Lanth'),('नाथ','Nath'),('बाल','Laal'),('सिंह','Singh'),('यादव','Yadav'),('राव','Rao'),('चौधरी','Choudhary'),('ज्ञान','Gyaan'),('क्षमा','Chhama'),('लक्ष्मी','Laxmi'),('हुसैन','Husain'),('विजय','Bijay'),('मीना','Mona'),('रिंकु','Rincu'),('वीरेन्द्र','Virendra'),('ममता','Mamta'),('तिवारी','Tiwari'))])
