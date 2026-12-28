"""which frames one machine renders: python plan.py STYLE PART PARTS -> lines 'shot frame,frame,...'"""
import json,sys,os
d=os.path.dirname(os.path.abspath(__file__));J=json.load(open(d+'/job.json'));T=json.load(open(d+'/'+J.get('dir','m1')+'/cut.json'));st,p,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);only=json.load(open(d+'/job.json')).get('only') or 'ABCDEFGHIJ'
F=[(k,i) for k,t in zip('ABCDEFGHIJ',T) if k in only for i in range(round(t*24))];F=F[len(F)*p//n:len(F)*(p+1)//n]
for k in 'ABCDEFGHIJ':
    q=[str(i) for a,i in F if a==k]
    if q:print(k,','.join(q))
