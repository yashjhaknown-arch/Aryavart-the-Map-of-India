# the way back: packed borders as plain TopoJSON again, for the scripts that ran before the packing
import json,sys,pkarc
for f in sys.argv[1:]:
    t=pkarc.load(f);json.dump(t,open(f,'w'),ensure_ascii=False,separators=(',',':'));print(f,len(t['arcs']),'lines')
