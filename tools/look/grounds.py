# makes the colour blocks of the site: one flat ground per section, with the inks, cards and map colours that go with it
import sys,re
def h2(h):return [int(h[i:i+2],16)/255 for i in (1,3,5)]
def x2(c):return '#'+''.join('%02x'%max(0,min(255,round(v*255))) for v in c)
lin=lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
gam=lambda v:12.92*v if v<=.0031308 else 1.055*max(v,0)**(1/2.4)-.055
def lab(h):
    r,g,b=[lin(v) for v in h2(h)]
    l,m,s=[(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3),(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3),(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)]
    return [.2104542553*l+.7936177850*m-.0040720468*s,1.9779984951*l-2.4285922050*m+.4505937099*s,.0259040371*l+.7827717662*m-.8086757660*s+0]
def unlab(L):
    a=L;l=(a[0]+.3963377774*a[1]+.2158037573*a[2])**3;m=(a[0]-.1055613458*a[1]-.0638541728*a[2])**3;s=(a[0]-.0894841775*a[1]-1.2914855480*a[2])**3
    return x2([gam(v) for v in (4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.7076147010*s)])
def mix(a,b,t):A,B=lab(a),lab(b);return unlab([x+(y-x)*t for x,y in zip(A,B)])
lum=lambda h:sum(w*lin(v) for w,v in zip((.2126,.7152,.0722),h2(h)))
def cr(a,b):x,y=sorted((lum(a),lum(b)),reverse=True);return (x+.05)/(y+.05)
def ink_to(c,ink,grounds,need):
    """the palest mix of ink that still reads on every ground"""
    t=.6
    while t>0:
        m=mix(ink,c,t)
        if all(cr(m,g)>=need for g in grounds):return m
        t-=.02
    return ink
W='#ffffff'
# ground, ink, accent (marks), link, amounts q1..q5, more and less d1..d7
BLU=['#e3eefb','#a9cdf5','#5d9fe8','#1f66cc','#0a327f'];TEA=['#e0f3ea','#9fdccb','#4db7a3','#0f857a','#07504f'];MAR=['#fff1dc','#f6c6a0','#e07f66','#a83c48','#5e1433']
DIV=['#1a55ae','#6ba0dd','#bdd7f1','#fdf3df','#fbcb84','#f0913c','#c94c20'];DIVD=['#62aef5','#3f7fc4','#2c4c78','#4a4a52','#8a6330','#d28430','#ffa552']
DK=['#24406f','#2f6bb8','#4a9be6','#93cbf7','#e6f4ff']
K={
 'cream':dict(bg='#f8e0b4',ink='#0b1a3c',mari='#b8300f',link='#0a3f9c',card=.70,q=BLU,d=DIV),
 'peach':dict(bg='#fcaf8e',ink='#0b1a3c',mari='#8e1538',link='#0a3483',card=.76,q=MAR,d=DIV),
 'orange':dict(bg='#fc8838',ink='#061433',mari='#7c1230',link='#0a2f86',card=.78,q=BLU,d=DIV),
 'pink':dict(bg='#f8a0c4',ink='#0b1740',mari='#8c1251',link='#0a3483',card=.78,q=TEA,d=DIV),
 'teal':dict(bg='#00a490',ink='#03182b',mari='#6b1024',link='#062c6b',card=.84,q=['#fff3cf','#ffd06e','#fc8838','#d9482b','#7c1838'],d=DIV),
 'blue':dict(bg='#1865d0',ink='#ffffff',mari='#ffd25e',link='#d8e8ff',card=-.24,q=['#ffffff','#ffe9b8','#fcb04a','#f47a2c','#c93c22'],lit=1,d=['#8fc4ff','#5c97e6','#3b70c4','#c9d3e6','#ffd79a','#ffad52','#ff8738'],dk=1),
 'deep':dict(bg='#083ca4',ink='#ffffff',mari='#ffc94f',link='#cfe1ff',card=-.24,q=['#ffffff','#d6e8ff','#9cc3f8','#ffc94f','#fc8838'],lit=1,d=['#8fc4ff','#5c97e6','#3b70c4','#c9d3e6','#ffd79a','#ffad52','#ff8738'],dk=1),
 'purple':dict(bg='#120422',ink='#f8f2ff',mari='#ffb547',link='#d8bcff',card=.09,paper='#e6d8fb',q=['#3a1d63','#6a3fae','#9c70e6','#c9abff','#f3eaff'],d=DIVD,dk=1),
 'navy':dict(bg='#040c18',ink='#f4f4f0',mari='#ff9a4a',link='#a9cfff',card=.09,paper='#f4f4f0',q=['#4a1620','#9b2a22','#e4572a','#fc9a3c','#ffe08a'],d=DIVD,dk=1),
 # the same grounds for the dark mode
 'cream-d':dict(bg='#0a1a38',ink='#f3f1ea',mari='#ffa24d',link='#a6ccff',card=.07,q=DK,d=DIVD,dk=1),
 'peach-d':dict(bg='#3a0f1e',ink='#fdeee6',mari='#ffb07a',link='#ffc9b3',card=.07,q=['#6a2636','#a8404a','#dd6d5a','#f9a883','#ffe6d2'],d=DIVD,dk=1),
 'orange-d':dict(bg='#3a1606',ink='#fdf0e4',mari='#ffab5e',link='#ffd0a3',card=.07,q=['#4a3d4e','#3f6ca8','#4a9be6','#93cbf7','#e6f4ff'],d=DIVD,dk=1),
 'pink-d':dict(bg='#3a0b2a',ink='#fdeaf4',mari='#ff9ccb',link='#ffc3e0',card=.07,q=['#3d4350','#1f7a72','#2fb39f','#86dfcb','#e0fbf2'],d=DIVD,dk=1),
 'teal-d':dict(bg='#04332f',ink='#e9fbf6',mari='#ffb066',link='#9fe9da',card=.07,q=['#5a3a2c','#a3482e','#ea7a34','#ffbd5c','#fff0c2'],d=DIVD,dk=1),
 'blue-d':dict(bg='#0a2456',ink='#eef4ff',mari='#ffc75c',link='#b9d6ff',card=.07,q=['#2c5296','#6f8fc4','#e6c58c','#fcae48','#ff8a3c'],d=DIVD,dk=1),
 'deep-d':dict(bg='#061a48',ink='#eef4ff',mari='#ffc75c',link='#b9d6ff',card=.07,q=['#1f4488','#3f77cc','#7cb0f0','#c0dcfb','#ffffff'],d=DIVD,dk=1),
}
for q in('purple','navy'):K[q+'-d']={a:b for a,b in K[q].items()if a!='paper'}
def tok(n):
    k=K[n];bg,ink=k['bg'],k['ink'];dk=k.get('dk');T={}
    card=mix(bg,W,k['card']) if k['card']>0 else mix(bg,'#000d2e',-k['card'])
    T['bg']=T['sea']=bg;T['card']=card
    if dk:
        T['soft']=mix(card,W,.09);T['rule']=mix(card,W,.2);T['hard']=mix(card,W,.42)
        T['land']=mix(bg,W,.16);T['nb']=mix(bg,W,.07);T['none']=mix(bg,W,.24)
        T['bland']=mix(bg,W,.13);T['mute']=ink_to(bg,ink,[bg,card,T['soft']],4.8)
        T['wave']=ink_to(bg,ink,[bg],3.4);T['state']=mix(ink,bg,.12);T['seat']=mix(ink,bg,.32);T['shade']='#000000'
        T['deep']=W if n in('blue','deep') else mix(k['link'],W,.25);T['deep2']=T['deep']
        T['grid']=mix(bg,W,.32);T['mtc']=ink_to(card,ink,[card,T['soft']],4.7)
        T['bline']=mix(ink,bg,.3)+'99';T['bedge']=mix(ink,bg,.18);T['grat']=mix(bg,W,.5)+'2e';T['lnk']=ink
        if k.get('paper'):T['bland']=k['paper'];T['bedge']=mix(bg,k['paper'],.06);T['bline']=mix(bg,k['paper'],.12)+'7a'
        if k.get('lit'):
            T['land']=mix(bg,W,.9);T['none']=mix(bg,W,.78);T['bland']=mix(bg,W,.93);T['lnk']='#0a1a3c';T['state']='#16305f';T['seat']='#3c5f9a';T['bedge']='#16305f';T['bline']='#16305f80'
    else:
        T['soft']=mix(card,bg,.38);T['rule']=mix(card,mix(bg,ink,.32),.42);T['hard']=mix(bg,ink,.34)
        T['land']=mix(bg,W,.86);T['nb']=mix(bg,W,.2);T['none']=mix(mix(bg,W,.62),'#8a8f98',.14)
        T['bland']=mix(bg,W,.88);T['mute']=ink_to(bg,ink,[bg,card,T['soft']],4.6)
        T['wave']=ink_to(bg,ink,[bg],3.4);T['state']=mix(ink,bg,.08);T['seat']=mix(ink,bg,.25);T['shade']=mix(bg,ink,.72)
        T['deep']=T['deep2']=ink;T['bline']=mix(ink,bg,.18)+'8c';T['bedge']=mix(ink,bg,.12);T['grat']=mix(bg,ink,.6)+'2b';T['lnk']=ink
        T['grid']=mix(bg,W,.5);T['mtc']=ink_to(card,ink,[card,T['soft']],4.7)
    T['ink']=ink;T['mari']=k['mari'];T['link']=k['link'];T['glo']=k['q'][3] if not dk else k['mari'];T['key']=T['rule']
    T['edge']=mix(card,W,.5) if not dk else mix(card,'#000000',.12)
    for i,c in enumerate(k['q']):T['q%d'%(i+1)]=c
    for i,c in enumerate(k['d']):T['d%d'%(i+1)]=c
    return T,dk
if __name__=='__main__':
    out=[];bad=0
    for n in K:
        T,dk=tok(n)
        for a,b,m in [('ink','bg',7 if n not in('orange','teal','blue') else 5.4),('ink','card',7 if n!='blue' else 6.5),('mute','bg',4.5),('mute','card',4.5),('mute','soft',4.5),('link','card',4.5),('link','bg',3.8 if n in('orange','teal','blue') else 4.5),('mari','card',4.4),('mari','bg',3 if n in('orange','teal','blue','pink','peach') else 4.5),('state','land',7 if not dk else 5),('mtc','card',4.5),('mtc','soft',4.5),('deep','card',4.5),('land','sea',1.22)]:
            c=cr(T[a],T[b])
            if c<m:bad+=1;print('LOW',n,a,'on',b,round(c,2),'need',m)
        out.append('[data-kite=%s]{color-scheme:%s;%s}'%(n,'dark' if dk else 'light',';'.join('--%s:%s'%(a,b) for a,b in T.items())))
        if '-v' in sys.argv:print(n,{k:T[k] for k in('bg','card','soft','rule','land','nb','none','mute','wave','state')})
    f=sys.argv[1] if len(sys.argv)>1 and sys.argv[1][0]!='-' else 'style.css';c=open(f,encoding='utf-8').read();i=c.index('[data-kite=cream]{');j=c.index('\nhtml{background:var(--bg)')
    if not bad:open(f,'w',encoding='utf-8').write(c[:i]+'\n'.join(out)+c[j:])
    print('grounds',len(out),'weak contrasts',bad,'' if bad else 'written to '+f)
