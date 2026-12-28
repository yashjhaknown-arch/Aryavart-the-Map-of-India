# files cut off by the archive at 1 MB: collect the pages that are complete into a new file. mend.py IN OUT
import pymupdf as fitz,sys,glob,os,re
from multiprocessing import Pool
fitz.TOOLS.mupdf_display_errors(False);fitz.TOOLS.mupdf_display_warnings(False)
IN,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True)
def one(f):
    o=OUT+'/'+os.path.basename(f)
    try:
        d=fitz.open(f);n=d.page_count;P=[]
        for x in range(1,d.xref_length()):
            try:t=d.xref_object(x,compressed=True)
            except Exception:continue
            if re.search(r'/Type\s*/Page(?![a-zA-Z])',t):P.append(x)
        own=[]
        for i in range(n):
            try:own.append(d.page_xref(i))
            except Exception:pass
        P=own+[p for p in P if p not in own]
        if len(P)>n or (len(P) and n==0):
            r=d.pdf_catalog();x=d.get_new_xref();d.update_object(x,f'<</Type/Pages/Count {len(P)}/Kids[{" ".join(f"{p} 0 R" for p in P)}]>>')
            for p in P:d.xref_set_key(p,'Parent',f'{x} 0 R')
            d.xref_set_key(r,'Pages',f'{x} 0 R')
            b=d.tobytes(garbage=0,deflate=True);d=fitz.open('pdf',b)
        d.save(o,garbage=1,deflate=True);return os.path.basename(f),n,len(P),fitz.open(o).page_count
    except Exception as e:return os.path.basename(f),repr(e)[:90]
if __name__=='__main__':
    F=sorted(glob.glob(IN+'/*.pdf'),key=lambda f:int(re.sub(r'\D','',os.path.basename(f)) or 0))
    with Pool(4) as p:print(*p.imap(one,F,chunksize=1),sep='\n')
