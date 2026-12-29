# helper of skew.py: words of a page that belong together
import json
D='work/b14/f/au14u/'
def pages(n):
    J=json.load(open(D+f'{n}.pdf'));return [[(*w['bbox'],w['text']) for w in p['words'] if w['text'].strip()] for p in J['pages']],[(p['width'],p['height']) for p in J['pages']]
def lines(W,tol=9):
    L=[]
    for w in sorted(W,key=lambda w:(w[1]+w[3])/2):
        y=(w[1]+w[3])/2
        if L and abs(y-L[-1][0])<tol:L[-1][1].append(w)
        else:L.append([y,[w]])
    return [(y,sorted(r)) for y,r in L]
