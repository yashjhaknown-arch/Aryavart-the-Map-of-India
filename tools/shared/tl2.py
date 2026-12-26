# final reading of a Hindi name: keeps the spelling in use when it fits the Hindi letters, otherwise writes it by rule
import sys,re,unicodedata
B='./';sys.path.insert(0,B+'au');import tl
SUF='सिंह सिह संह सिहँ सिँह जहां जहाँ जहान प्रसाद परसाद नारायण नारायन नरायन नरायण चन्द्र चंद्र चन्द चंद बहादुर किशोर कुमारी कुमार मोहन शंकर गोपाल कृष्ण प्रताप प्रकाश परकाश भूषण रंजन मंगल श्रृंगार शृंगार सागर सेवक लखन निवास विलास बिलास बिहारी विहारी चरण शरण शेखर मुनि मनि मणि कान्त कांत नाथ दास देवी देव पाल राज राम जीत वीर बीर लाल दत्त कली कला वती मती पति बली बाला लता माला रानी रति दुलारी दुलारे प्यारी प्यारे अवतार आधार स्वरूप सरूप लोचन जीवन नन्दन नंदन पुर नगर गंज पट्टी टोला डीह गढ़ बाद'.split()
PRE='राम श्याम शिव प्रेम फूल ज्ञान चन्द्र चंद्र धर्म सूर्य'.split()
LET={'ए':'a','बी':'b','सी':'c','डी':'d','ई':'e','एफ':'f','जी':'g','एच':'h','आई':'i','जे':'j','के':'k','एल':'l','एम':'m','एन':'n','ओ':'o','पी':'p','क्यू':'q','आर':'r','एस':'s','यस':'s','टी':'t','यू':'u','वी':'v','डब्लू':'w','एक्स':'x','वाई':'y','जेड':'z','मो':'mohd','मु':'mohd','मौ':'mohd','मोह':'mohd','मोहम्मद':'mohammad','प्रो':'prof','एड':'adv','कु':'ku','डा':'dr','डॉ':'dr','डाॅ':'dr','श्री':'shri','श्रीमती':'smt','स्व':'late','ऐ':'a'}
EX={'सिहँ':'singh','सिँह':'singh','संह':'singh','सिंह':'singh','फिरोज':'firoz','हफीज':'hafiz','अजीज':'aziz','मुसाफिर':'musafir','बेगम':'begum','खातून':'khatoon','अंसारी':'ansari','जफर':'zafar','अन्सारी':'ansari','प्रिया':'priya','खॉ':'khan','खाँ':'khan','खां':'khan','खान':'khan','खा':'kha','सिह':'singh','उर्फ':'urf'}
FORCE={'खॉ':'khan','खाँ':'khan','उर्फ':'urf','उर्फ़':'urf'}
KEEP={'francis','alice','florence','francisca','lorence','rocky','vicky','rose','roselin','rosebell','daisy','dawood','siddiqui','israil','erica','cornellius','bobby','jacqueline','irfan'}
LSEQ=re.compile('(?:'+'|'.join(sorted((k for k,v in LET.items() if len(v)==1),key=len,reverse=True))+'){2,}')
base=lambda w:unicodedata.normalize('NFD',tl.fix(w)).replace(tl.NQ,'')
def one(w):
    b=base(w)
    if b in EX:return EX[b]
    if b in tl.FX:return tl.FX[b]
    w=tl.fix(w)
    for s in SUF:
        if w.endswith(s) and len(w)>len(s)+1 and not re.search('[\u094d]$',w[:-len(s)]) and len(re.findall('[क-हअ-औ]',w[:-len(s)]))>=2-('ि' in w[:-len(s)] or 'ु' in w[:-len(s)] or 'े' in w[:-len(s)] or 'ू' in w[:-len(s)] or 'ी' in w[:-len(s)]):return one(w[:-len(s)])+(EX.get(s) or tl.new(s))
    for s in PRE:
        r=w[len(s):]
        if w.startswith(s) and r and re.match('[क-हअ-औ](?!\u094d)',r) and len(re.findall('[क-ह]',r))>=2:return tl.new(s)+one(r)
    return tl.new(w)
def tidy(w,o):
    f=tl.fix(w)
    if not re.match('फ(ू|ु|े|ण|ाग|ाल|ट)',f):o=o.replace('ph','f')
    o=re.sub('n+(?=n[^aeiou])','',o);o=re.sub('r+(?=ri)','',o);o=re.sub(r'(.)\1\1+',r'\1\1',o);return o
AS={'ख':'k','घ':'g','छ':'c','झ':'j','ठ':'t','ढ':'d','थ':'t','ध':'d','भ':'b'}
def okh(w,l):
    """h where the Hindi has one, and none where it has not"""
    f=tl.fix(w);l=l.lower();h=len(re.findall('ह',f));x=re.sub('chh|kh|gh|ch|jh|th|dh|ph|bh|sh|rh|lh|nh|mh(?![aeiou])','',l).count('h');a=sum(f.count(c) for c in AS)+f.count('ः')
    n=l.count('h')-len(re.findall('ch|sh|ph',l))          # h left for ह and for the breathed letters
    if h and l.count('h')<1 and not re.search('सिंह|सिह|संह',f):return False
    i=0
    for c in f:
        k={'ख':'kh','घ':'gh','ठ':'th','थ':'th','ध':'dh','भ':'bh|v(?=$)','फ':'ph|f'}.get(c)
        if k:
            m=re.compile(k.replace('|v(?=$)','')).search(l,i)
            if not m:return False
            i=m.start()+1
    return True
def _spell(w,old):
    """w: Hindi word, old: spelling in use -> (spelling, changed?)"""
    if not re.search('[\u0900-\u097f]',w):return old,False
    m=re.match(r'^(.*?)[0०oO॰]+$',w)
    if m and m[1] and len(m[1])<=5:
        c=tl.fix(m[1])
        if c in LET:return LET[c],LET[c]!=old.lower()
        if len(re.findall('[क-हअ-औ]',c))==1:
            v=tl.new(c);v=re.sub('(?<=[^aeiou])a$','',v) if not re.search('[ा-ौ]',c) else v;return v or old,True
        w=m[1]
    if LSEQ.fullmatch(tl.fix(w)) and len(old)==len(re.findall('|'.join(sorted((k for k,v in LET.items() if len(v)==1),key=len,reverse=True)),tl.fix(w))):return old,False
    if tl.fix(w) in FORCE:return FORCE[tl.fix(w)],FORCE[tl.fix(w)]!=old.lower()
    if old.lower()==LET.get(tl.fix(w)):return old,False
    if '\ufffd' in w or re.search('[À-ÿ]',w):return old,False
    if old.lower() in KEEP or tl.good(tl.fix(w),old) and okh(w,old):return old,False
    c=tl.fix(w)
    if c in LET and c not in('जी','बी','ए','ई','ओ'):return LET[c],True
    n=tidy(w,one(w));return (n,n!=old.lower()) if n else ('',True)
if __name__=='__main__':
    for w in 'रामप्रसाद विजयकुमार अवधकिशोर अवध्किशोर धर्मनाथ र्ध्मनाथ अमरनाथ रामश्रृंगार धर्मेंंन्द्र शशिकला रामकली गुलाबचन्द्र फिरोज फूलमती फैसल सफीक आफरीन प्रेमनरायन शिवमुनि इन्द्रप्रताप उमाशंकर जितेन्द्रनाथ सुभाषचंद जगदम्बाप्रसाद मोहिउद्दीन बाबूलाल मनमोहन जयराम सुखदेव महादेव रघुनाथ रघुवीर गंगाराम देवराज जगजीवन कमलावती हीरावती शान्ति सावित्राी कैलाशचन्द्र क0 मो0 एस0 के ना० अ0 कु० डॉ0 फकताहैदरअली'.split():print(w,spell(w,'xxqq')[0],end=' | ')
    print()

NEE={'नईम':'Naeem','फईम':'Faeem','नइम':'Naeem','फहीम':'Faheem'}
def spell(w,old,*a):
    k=re.sub('[\u200b-\u200f]','',w)
    if k in NEE and old.lower() in('neem','eemam','nim','fim','heem'):return NEE[k],True
    r,c=_spell(w,old,*a)
    if c:r=re.sub('aii+','ai',re.sub('uu+','u',r))
    return r,c
