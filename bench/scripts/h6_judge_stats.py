import json
from math import comb, sqrt
key=json.load(open('results/.h6_blind_key.json'))
C=['c1','c2','c3','c4','old','new5']
def load(f):
    out={}
    for x in json.load(open(f)):
        k=key[x['id']]
        out[x['id']]={k[l]:(x[l],x.get(l+'_halluc',False)) for l in 'ABCDEF'}
    return out
S=load('results/h6_judged_s.json'); O=load('results/h6_judged_o.json')
assert len(S)==len(O)==45
agree=sum(S[i][c][0]==O[i][c][0] for i in S for c in C); print('label agreement',agree,'/',45*6)
def wil(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return round(c-h,2),round(c+h,2)
def mcn(b,c):
    n=b+c; return min(1,2*sum(comb(n,i) for i in range(min(b,c)+1))/2**n) if n else 1
for name,J in [('opus',O),('sonnet',S)]:
    print('==',name)
    for c in C:
        k=sum(J[i][c][0]=='correct' for i in J); h=sum(J[i][c][1] for i in J); na=sum(J[i][c][0]=='no_answer' for i in J)
        print(f'{c:5} correct {k}/45 {wil(k,45)} halluc {h} no_answer {na}')
    for a,b in [('c1','c3'),('c2','c3'),('c1','c4'),('c3','c4'),('new5','c4'),('new5','c3'),('old','c2'),('c1','old')]:
        x=sum(J[i][a][0]=='correct' and J[i][b][0]!='correct' for i in J); y=sum(J[i][b][0]=='correct' and J[i][a][0]!='correct' for i in J)
        print(f'  {a} only {x}, {b} only {y}, p={mcn(x,y):.4f}')
# agreement with prior judgments for old/new5 (opus)
prev={}
for f,kf in [('h2c_judged_o','.h2c_blind_key'),('h2b_judged2','.h2b_blind2_key')]:
    try:
        k2=json.load(open(f'results/{kf}.json'))
        for x in json.load(open(f'results/{f}.json')):
            for l in 'AB': prev[(x['id'],k2[x['id']][l])]=x[l]
    except Exception as e: print('prev skip',f,e)
m=[(O[i][c][0]==prev[(i,c)]) for i in O for c in ['old','new5'] if (i,c) in prev]
print('opus vs previous judgments old/new5 agree',sum(m),'/',len(m))
