# Malayalam to English letters
import re,unicodedata as U
C=dict(zip('കഖഗഘങചഛജഝഞടഠഡഢണതഥദധനപഫബഭമയരറലളഴവശഷസഹ','k kh g gh ng ch chh j jh nj t th d dh n th th d dh n p ph b bh m y r r l l zh v s sh s h'.split()))
V=dict(zip('അആഇഈഉഊഋഎഏഐഒഓഔ','a a i ee u oo ri e e ai o o au'.split()));S=dict(zip('ാിീുൂൃെേൈൊോൌൗ','a i ee u oo ri e e ai o o au au'.split()));H=dict(zip('ൻർൽൾൺൿ',['n','r','l','l','n','k']))
FX=[('ക്ഷ','ksh'),('റ്റ','tt'),('ന്റ','nt'),('ങ്ങ','ng'),('ഞ്ച','nch'),('ങ്ക','nk'),('ത്ത','th'),('ന്ത','nth'),('ച്ച','ch'),('ഞ്ഞ','nj'),('ട്ട','tt'),('ക്ക','kk'),('ണ്ട','nd'),('മ്പ','mb')]
L=dict(zip('എ ബി സി ഡി ഇ എഫ് ജി എച്ച് ഐ ജെ കെ എൽ എം എൻ ഒ പി ക്യു ആർ എസ് ടി യു വി ഡബ്ല്യു എക്സ് വൈ ഇസഡ്'.split(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ'))
L['എസ്സ്']='S'
KN={'ജോൺ':'john','തോമസ്':'thomas','ജോർജ്':'george','ജോർജ്ജ്':'george','വർഗീസ്':'varghese','വർഗ്ഗീസ്':'varghese','ജോസഫ്':'joseph','മാത്യു':'mathew','ആന്റണി':'antony','അസീസ്':'azeez','ജോസ്':'jose','ജെയിംസ്':'james','പോൾ':'paul','അഡ്വ':'adv','ചാക്കോ':'chacko','ജേക്കബ്':'jacob','ഡോ':'dr','മേരി':'mary','ഫിലിപ്പ്':'philip','സാം':'sam','ലിൻസി':'lincy','റിൻസി':'rincy','ബിന്ദു':'bindu','സുരേഷ്':'suresh','മുഹമ്മദ്':'muhammed','സ്റ്റീഫൻ':'stephen'}
def name(s):
  s=U.normalize('NFC',str(s));s=re.sub('([നരലളണ])്\u200d',lambda m:dict(zip('നരലളണ','ൻർൽൾൺ'))[m[1]],s);s=re.sub('[\u200b-\u200f\xa0]','',s);o=[]
  for w in re.split(r'[\s.,/()\-:;*]+',s):
    if not w: continue
    x=L.get(w) or KN.get(w) or ml(w)
    if x: o.append(x[:1].upper()+x[1:].lower())
  r=' '.join(o);return re.sub(r'[^\x20-\x7e]','',r)
def ml(t):
  t=U.normalize('NFC',t);t=re.sub('ന്\u200d','ൻ',t);t=re.sub('ര്\u200d','ർ',t);t=re.sub('ല്\u200d','ൽ',t);t=re.sub('ള്\u200d','ൾ',t);t=re.sub('ണ്\u200d','ൺ',t);t=re.sub('[\u200b-\u200f]','',t);o='';i=0;n=len(t)
  def tail(i,o):  # vowel after a consonant
    if i<n and t[i]=='്': return i+1,o
    if i<n and t[i] in S: return i+1,o+S[t[i]]
    return i,o+'a'
  while i<n:
    for a,b in FX:
      if t.startswith(a,i): i,o=tail(i+len(a),o+b);break
    else:
      c=t[i];i+=1
      if c in C: 
        k=C[c]
        if c=='ട' and o and i<n: k='d'
        i,o=tail(i,o+k)
      elif c in V:o+=V[c]
      elif c in H:o+=H[c]
      elif c=='ം':o+='m'
      elif ord(c)<128:o+=c
  o=re.sub('ee$','i',re.sub('oo$','u',o));return re.sub(r'(.)\1\1+',r'\1\1',o)
