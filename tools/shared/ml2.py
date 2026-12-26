# Malayalam names in the usual English spelling (rules of ml.py, with the letters and the common names put right)
import re,unicodedata as U,sys
B='./';sys.path.insert(0,B)
C=dict(zip('കഖഗഘങചഛജഝഞടഠഡഢണതഥദധനപഫബഭമയരറലളഴവശഷസഹ','k kh g gh ng ch chh j jh nj t th d dh n th th d dh n p f b bh m y r r l l zh v s sh s h'.split()))
V=dict(zip('അആഇഈഉഊഋഎഏഐഒഓഔ','a a i ee u oo ri e e ai o o ou'.split()));S=dict(zip('ാിീുൂൃെേൈൊോൌൗ','a i ee u oo ri e e ai o o ou ou'.split()));H=dict(zip('ൻർൽൾൺൿ',['n','r','l','l','n','k']))
FX=[('ക്ഷ','ksh'),('സ്റ്റ','st'),('ന്റ','nt'),('ൻ്റ','nt'),('ൻറ','nt'),('ഴ്സ','rc'),('ത്സ','ls'),('ഞ്ജ','nj'),('റ്റ','tt'),('ങ്ങ','ng'),('ഞ്ച','nch'),('ങ്ക','nk'),('ത്ത','th'),('ന്ത','nth'),('ച്ച','ch'),('ഞ്ഞ','nj'),('ട്ട','tt'),('ക്ക','kk'),('ണ്ട','nd'),('മ്പ','mb')]
L=dict(zip('എ ബി സി ഡി ഇ എഫ് ജി എച്ച് ഐ ജെ കെ എൽ എം എൻ ഒ പി ക്യു ആർ എസ് ടി യു വി ഡബ്ല്യു എക്സ് വൈ ഇസഡ്'.split(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ'))
L.update({'എസ്സ്':'S','റ്റി':'T','യൂ':'U','എച്':'H','എന്':'N','എല്':'L','ആര്':'R','ക്യൂ':'Q','ഈ':'E'})
KN={'ജോൺ':'john','ജോൺസൺ':'johnson','ജോൺസൻ':'johnson','ജോൺസന്':'johnson','ജോണി':'johny','തോമസ്':'thomas','ജോർജ്':'george','ജോർജ്ജ്':'george','വർഗീസ്':'varghese','വർഗ്ഗീസ്':'varghese','ജോസഫ്':'joseph','മാത്യു':'mathew','മാത്യൂ':'mathew','ആന്റണി':'antony','ആന്റണി':'antony','ആന്റോ':'anto','ആൻറണി':'antony','ആൻ്റണി':'antony','ആൻറോ':'anto','ആൻ്റോ':'anto','ഫ്രാൻസിസ്':'francis','ഫ്രാൻസീസ്':'francis','വിൻസെൻറ്':'vincent','വിൻസെൻ്റ്':'vincent','വിൻസന്റ്':'vincent','വിൻസൻറ്':'vincent','ജസ്റ്റിൻ':'justin','ഷാൻറി':'shanty','ഷാന്റി':'shanty','അസീസ്':'azeez','ജോസ്':'jose','ജെയിംസ്':'james','ജെയിംസ്':'james','പോൾ':'paul','പൗലോസ്':'paulose','അഡ്വ':'adv','ചാക്കോ':'chacko','ജേക്കബ്':'jacob','ഡോ':'dr','മേരി':'mary','ഫിലിപ്പ്':'philip','ഫിലിപ്പോസ്':'philipose','ഫിലോമിന':'philomina','സാം':'sam','ലിൻസി':'lincy','റിൻസി':'rincy','ജാൻസി':'jancy','ജിൻസി':'jincy','എൽസി':'elsy','ലിസി':'lissy','മേഴ്സി':'mercy','മേഴ്സി':'mercy','ഗ്രേസി':'gracy','ബിന്ദു':'bindu','സുരേഷ്':'suresh','മുഹമ്മദ്':'muhammed','സ്റ്റീഫൻ':'stephen','സെബാസ്റ്റ്യൻ':'sebastian','ബെന്നി':'benny','സണ്ണി':'sunny','ബേബി':'baby','ജോയി':'joy','ജോയ്':'joy','റോയി':'roy','റോയ്':'roy','സേവ്യർ':'xavier','അഗസ്റ്റിൻ':'augustine','അഗസ്റ്റ്യൻ':'augustine','ആലീസ്':'alice','ആലിസ്':'alice','എബ്രഹാം':'abraham','അബ്രഹാം':'abraham','മത്തായി':'mathai','കുര്യാക്കോസ്':'kuriakose','ചെറിയാൻ':'cherian','കുര്യൻ':'kurian','വിൽസൺ':'wilson','വിത്സൻ':'wilson','വിൽസൻ':'wilson','വിത്സൺ':'wilson','ടോമി':'tomy','ജോളി':'jolly','മോളി':'molly','ഐസക്ക്':'isaac','ഐസക്':'isaac','സോണി':'sony','മാസ്റ്റർ':'master','മാസ്റ്റര്':'master','ടീച്ചർ':'teacher','ടീച്ചര്':'teacher','ഷൈനി':'shiny','നായർ':'nair','അബൂബക്കർ':'aboobacker','യൂസഫ്':'yusuf','ആനി':'annie','മറിയാമ്മ':'mariamma','ഏലിയാമ്മ':'eliamma','ജോബി':'joby','ആന്റോ':'anto','ജൂലിയസ്':'julius','ലൂസി':'lucy','ഡെയ്സി':'daisy','ഡെയ്സി':'daisy','ഡേവിഡ്':'david','ഡേവിസ്':'davis','പീറ്റർ':'peter','റോബർട്ട്':'robert','റോസ്':'rose','സ്റ്റാൻലി':'stanley','സ്റ്റെല്ല':'stella','ക്രിസ്റ്റി':'christy','ജോസഫൈൻ':'josephine','നാൻസി':'nancy','മോൻസി':'moncy','മിൽട്ടൺ':'milton','ഷേർളി':'shirley','ഷേർലി':'shirley','ഷെർലി':'sherly','ലില്ലി':'lilly','റാണി':'rani','വക്കീൽ':'vakkeel','ജോർജ്കുട്ടി':'georgekutty','കുട്ടി':'kutty','ഉണ്ണി':'unni'}
def norm(s):
    s=U.normalize('NFC',str(s)).replace('\u0d66','ം').replace('\u0d6f','ൻ')
    s=re.sub('([നരലളണ])്\u200d',lambda m:dict(zip('നരലളണ','ൻർൽൾൺ'))[m[1]],s);return re.sub('[\u200b-\u200f\xa0]','',s)
def ml(t):
    o='';i=0;n=len(t)
    def tail(i,o):
        if i<n and t[i]=='്':return i+1,o
        if i<n and t[i] in S:return i+1,o+S[t[i]]
        return i,o+'a'
    while i<n:
        for a,b in FX:
            if t.startswith(a,i):i,o=tail(i+len(a),o+b);break
        else:
            c=t[i];i+=1
            if c in C:
                k=C[c]
                if c=='ട' and o and i<n:k='d'
                if c=='ശ' and i<n and t[i]=='്' and i+1==n:k='sh'
                if c=='ശ' and o and i<n and re.match('[ാ]?$',t[i:]):k='sh'
                i,o=tail(i,o+k)
            elif c in V:o+=V[c]
            elif c in H:o+=H[c]
            elif c=='ം':o+='n' if i<n and t[i] in'ഗഘ' else 'm'
            elif ord(c)<128:o+=c
    o=re.sub('ee$','i',re.sub('oo$','u',o));o=re.sub('ശ','sh',o);return re.sub(r'(.)\1\1+',r'\1\1',o)
def name(s):
    s=norm(s);s=re.sub(r'\s*\(.*?\)\s*$','',s) if re.search(r'^[^()]{4,}\(',s) and 0 else s;o=[]
    for w in re.split(r'[\s.,/()\-:;*]+',s):
        if not w:continue
        x=L.get(w) or KN.get(w) or ml(w)
        if x:o.append(x[:1].upper()+x[1:].lower())
    return re.sub(r'[^\x20-\x7e]','',' '.join(o))
if __name__=='__main__':
    import pickle,collections as K
    from ml import name as old
    k,_=pickle.load(open(B+'out/kl25.pkl','rb'));k=k if hasattr(k,'columns') else _;c=K.Counter()
    for n in k[k.Status=='Won'].Candidate_Name:
        for t in re.split(r'[\s.,()]+',norm(n)):
            if t and old(t)!=name(t):c[t]+=1
    print(len(c),sum(c.values()));print(' '.join(f'{t}={old(t)}>{name(t)}({n})' for t,n in c.most_common(330)))
