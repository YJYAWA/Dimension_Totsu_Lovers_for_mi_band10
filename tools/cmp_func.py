import sys
sys.stdout.reconfigure(encoding="gbk", errors="replace")
def func_at(L, i):
    k=i
    while k>0 and not L[k].startswith('local function proc_'): k-=1
    return k
jp=open('D:/to/v2/lua/jp.lua',encoding='utf-8').read().split('\n')
cn=open('D:/to/v2/lua/cn.lua',encoding='utf-8').read().split('\n')
needle=sys.argv[1] if len(sys.argv)>1 else '紧急播报'
hits=[i for i,l in enumerate(cn) if needle in l]
print('hits',len(hits))
i=hits[0]
f=func_at(cn,i); fname=cn[f].split('(')[0]
print('cn line',i, cn[i].strip()[:80], '| func', fname, 'line', f+1)
j=next(j for j,l in enumerate(jp) if l.startswith(fname+'('))
def texts(L, s):
    out=[]; k=s+1
    while k<len(L) and not L[k].startswith('local function proc_'):
        if '"' in L[k]: out.append((k+1,L[k].strip()))
        k+=1
    return out
tj=texts(jp,j); tc=texts(cn,i)
print('JP texts',len(tj),'CN texts',len(tc))
n=int(sys.argv[2]) if len(sys.argv)>2 else 16
for (la,a),(lb,b) in list(zip(tj,tc))[:n]:
    print(' JP L%d: %s'%(la,a[:100])); print(' CN L%d: %s'%(lb,b[:100]))
