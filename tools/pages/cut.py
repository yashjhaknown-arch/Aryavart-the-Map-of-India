# the three typefaces, cut down to the characters of the site -> out/*.woff2 (fonts/ of the website)
import subprocess,sys,os,glob
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
U='U+20-7E,U+A0-FF,U+100,U+101,U+131,U+152,U+153,U+2BB,U+2BC,U+2C6,U+2DA,U+2DC,U+2010-2015,U+2018-201E,U+2020-2022,U+2026,U+202F,U+2030,U+2032,U+2033,U+2039,U+203A,U+2044,U+20AC,U+20B9,U+2122,U+2190-2193,U+2212,U+2215,U+2248,U+2264,U+2265'
F="calt,ccmp,clig,kern,liga,locl,mark,mkmk,rlig,rvrn,tnum,lnum,pnum"
os.makedirs('out',exist_ok=True)
v=TTFont('src/aneklatin-AnekLatin-VF.ttf');v=instancer.instantiateVariableFont(v,{'wdth':88,'wght':(500,700)});v.save('out/anek.ttf')
def cut(src,dst,u,feat=F):subprocess.run([sys.executable,'-m','fontTools.subset',src,'--unicodes='+u,'--layout-features='+feat,'--flavor=woff2','--output-file=out/'+dst,'--notdef-outline','--hinting','--desubroutinize'],check=True)
cut('out/anek.ttf','anek-latin.woff2',U)
for w,n in((400,'Regular'),(600,'SemiBold'),(700,'Bold')):cut(f'src/mukta-Mukta-{n}.ttf',f'mukta-{w}.woff2',U)
cut('src/yatraone-YatraOne-Regular.ttf','yatra-one.woff2','U+20-7E,U+906,U+924,U+92F,U+930,U+935,U+93E,U+94D,U+200C,U+200D',F+',nukt,akhn,rphf,blwf,half,pstf,vatu,cjct,pres,abvs,blws,psts,haln,abvm,blwm,dist')
for f in sorted(glob.glob('out/*.woff2')):print(f,os.path.getsize(f))
