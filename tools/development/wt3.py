import re,sys,html      # reads the tables of an encyclopedia page
def clean(s):
    s=re.sub(r'<ref[^>]*/>','',s);s=re.sub(r'<ref.*?</ref>','',s,flags=re.S);s=re.sub(r'<!--.*?-->','',s,flags=re.S)
    s=re.sub(r'\{\{(?:coord|Coord)\|([^}]*)\}\}',lambda m:'@'+m[1].replace('|',' ')+'@',s)
    s=re.sub(r'\{\{(?:convert|cvt|Convert)\|([^|}]*)\|([^|}]*)[^}]*\}\}',r'\1 \2',s);s=re.sub(r'\{\{(?:sort|nts|dts|Sort|ntsh|small|nowrap|yes|no|partial)\|([^{}]*)\}\}',lambda m:m[1].split('|')[-1],s)
    for _ in range(3):s=re.sub(r'\{\{[^{}]*\}\}','',s)
    s=re.sub(r'\[\[(?:File|Image):[^\]]*\]\]','',s);s=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',s);s=re.sub(r'<br ?/?>',', ',s);s=re.sub(r'<[^>]+>','',s);s=s.replace("'''",'').replace("''",'');return re.sub(r'\s+',' ',html.unescape(s)).strip()
def tables(f):
    t=open(f,errors='ignore').read();h='';out=[];cur=None;d=0
    t=re.sub(r'<ref[^>]*/>','',t);t=re.sub(r'<ref.*?</ref>','',t,flags=re.S);t=re.sub(r'<!--.*?-->','',t,flags=re.S)
    for l in t.split('\n'):
        m=re.match(r'^(=+)\s*(.*?)\s*=+\s*$',l)
        if m:h=m[2]
        if l.lstrip().startswith('{|'):
            d+=1
            if d==1:cur=[h,[[]]];continue
        if l.lstrip().startswith('|}'):
            d-=1
            if d==0 and cur:out.append(cur);cur=None
            continue
        if cur is None:continue
        s=l.strip()
        if s.startswith('|-'):cur[1].append([]);continue
        if s.startswith('|+'):continue
        if s[:1] in '|!':
            for c in re.split(r'\|\||!!',s[1:]):
                c=re.sub(r'^\s*(?:(?:[a-zA-Z-]+\s*=\s*(?:"[^"]*"|\S+)\s*)+)\|(?!\|)','',c);cur[1][-1].append(c)
        elif cur[1][-1]:cur[1][-1][-1]+='\n'+l
    return [(clean(h),[[clean(c) for c in r] for r in R if r]) for h,R in out]
if __name__=='__main__':
    lim=int(sys.argv[2]) if len(sys.argv)>2 else 5;want=sys.argv[3] if len(sys.argv)>3 else ''
    for i,(h,R) in enumerate(tables(sys.argv[1])):
        if want and not re.search(want,h,re.I):continue
        print(f'## {i} [{h}] rows {len(R)}')
        for r in R[:lim]:print('  '+' | '.join(c[:int(sys.argv[4]) if len(sys.argv)>4 else 60] for c in r))
