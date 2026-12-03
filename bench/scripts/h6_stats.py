import json, re, statistics as st, sys
from math import comb
R=lambda f: json.load(open(f'results/{f}.json'))
c13={x['id']:x for x in R('h6_4b')}; c4={x['id']:x for x in R('h6_9b')}
def wilcoxon_p(d):
    d=[x for x in d if x!=0]; n=len(d)
    r=sorted(range(n),key=lambda i:abs(d[i])); ranks=[0]*n; i=0
    while i<n:
        j=i
        while j+1<n and abs(d[r[j+1]])==abs(d[r[i]]): j+=1
        for k in range(i,j+1): ranks[r[k]]=(i+j)/2+1
        i=j+1
    W=sum(ranks[i] for i in range(n) if d[i]>0); mu=n*(n+1)/4; sd=(n*(n+1)*(2*n+1)/24)**.5
    from math import erf
    z=(abs(W-mu)-.5)/sd; return 2*(1-0.5*(1+erf(z/2**.5)))
ids=list(c13)
rows={c:[c13[i][c] for i in ids] for c in ['c1','c2','c3']}; rows['c4']=[c4[i]['c4'] for i in ids]
for c,v in rows.items():
    print(c,'sec med',st.median(x['seconds'] for x in v),'tok med',st.median(x['first_input_tokens'] or 0 for x in v),
      'overflow runs',sum(x['context_overflows']>0 for x in v),'timeouts',sum(x['rc']==124 for x in v),'is_error',sum(bool(x['is_error']) for x in v),'empty',sum(not (x['answer'] or '').strip() for x in v))
for a,b in [('c1','c3'),('c2','c3'),('c1','c2')]:
    d=[rows[a][i]['seconds']-rows[b][i]['seconds'] for i in range(50)]
    print(a,'vs',b,'diff med',st.median(d),b,'faster',sum(x>0 for x in d),'p',round(wilcoxon_p(d),5))
d=[rows['c3'][i]['seconds']-rows['c4'][i]['seconds'] for i in range(50)]
print('c3 vs c4 (block-confounded) diff med',st.median(d),'c4 faster',sum(x>0 for x in d))
for f in ['h6_server_4b.log','h6_server_9b.log','h6_server_9b_part1.log']:
    p=[float(x) for x in re.findall(r'peak ([0-9.]+)GB this request',open('results/'+f).read())]
    print(f,'n',len(p),'max',max(p),'median',st.median(p))
