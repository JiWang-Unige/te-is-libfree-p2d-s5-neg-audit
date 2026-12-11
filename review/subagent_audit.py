import pandas as pd, numpy as np, glob, os, itertools
D='./audit_sub/data'
ev=pd.read_csv(f'{D}/comb/events.tsv',sep='\t',dtype=str,keep_default_na=False)
print('events rows',len(ev),'unique ev',ev.ev.nunique()); print(ev.source.value_counts().to_string())
for c in ['disputed','ncall','main_train','site_dup','arm_A_train','arm_B_extra_train','test_DEV']:
    ev[c]=pd.to_numeric(ev[c],errors='coerce')
print('resL values',ev.resL.value_counts().to_dict()); print('resR',ev.resR.value_counts().to_dict())
print('empty elem_cl_v1',(ev.elem_cl_v1=='').sum())
# ---- item 2 arm definitions
isP1=ev.source.str.startswith('p1_')
A_def=isP1&(ev.disputed==0)&(ev.ncall>0)
B_def=(ev.source=='D-NEW-TRAIN')&(ev.main_train==1)&(ev.ncall>0)
dev=ev.source=='D-NEW-DEV'
print('arm_A_train==def',(A_def==(ev.arm_A_train==1)).all(),'nA',int(A_def.sum()),'flag',int((ev.arm_A_train==1).sum()))
print('arm_B_extra==def',(B_def==(ev.arm_B_extra_train==1)).all(),'nBx',int(B_def.sum()),'flag',int((ev.arm_B_extra_train==1).sum()))
print('test_DEV==dev',(dev==(ev.test_DEV==1)).all(), int(dev.sum()), int((ev.test_DEV==1).sum()))
clA=set(ev.elem_cl_v1[ev.arm_A_train==1]); clBx=set(ev.elem_cl_v1[ev.arm_B_extra_train==1]); clD=set(ev.elem_cl_v1[dev])
print('clusters A',len(clA),'Bextra',len(clBx),'Bextra new (not in A)',len(clBx-clA),'A∪Bx',len(clA|clBx),'DEV',len(clD))
print('DEV∩A',len(clD&clA),'DEV∩Bx',len(clD&clBx))
print('DEV∩any nonDEV cluster',len(clD&set(ev.elem_cl_v1[~dev])))
print('Bextra events in clusters seen in A',int(ev[(ev.arm_B_extra_train==1)].elem_cl_v1.isin(clA).sum()),'of',int(B_def.sum()))
print('training-ratio clusters (A∪Bx)/A',len(clA|clBx)/len(clA))
# ---- preds
P={}
for f in sorted(glob.glob(f'{D}/preds/pred_*.tsv')):
    b=os.path.basename(f)[5:-4]; m,c,s=b.split('_'); P[(m,c,int(s[1:]))]=pd.read_csv(f,sep='\t',dtype={'ev':str})
print('n jobs',len(P))
evsets={k:frozenset(v.ev) for k,v in P.items()}
print('distinct ev sets across jobs',len(set(evsets.values())),'sizes',sorted(set(len(v) for v in P.values())),'dups in any',any(v.ev.duplicated().any() for v in P.values()))
devids=set(ev.ev[dev]); s0=next(iter(evsets.values()))
print('pred ev == DEV ids',s0==devids,'pred-not-dev',len(s0-devids),'dev-not-pred',len(devids-s0))
meta=pd.DataFrame([dict(model=k[0],cfg=k[1],seed=k[2],ntrain=v.ntrain.unique().tolist(),ktrain=v.ktrain.unique().tolist(),nnew=v.nnew.unique().tolist()) for k,v in P.items()])
print(meta.to_string())
# seeds identical?
for m in ['seqp','tool']:
  for c in ['A','B','F0.125','F0.25','F0.5']:
    V=[P[(m,c,s)].set_index('ev').loc[sorted(s0),'c2'].values for s in range(5)]
    same=sum((V[i]==V[j]).all() for i,j in itertools.combinations(range(5),2))
    print(m,c,'identical seed pairs c2',same,'/10','per-seed c2 mean',[round(v.mean(),4) for v in V])
# ---- per-event seed means
cols=['c0','c2','c5','orcD2','orcG2']
E=ev.set_index('ev')
def M(m,c,col='c2'):
    return pd.concat([P[(m,c,s)].set_index('ev')[col] for s in range(5)],axis=1).mean(1)
sets={}
d=E.loc[sorted(s0)]
prim=(d.resL!='unresolved')&(d.resR!='unresolved')
sets['primary']=d.index[prim]; sets['primary_indep']=d.index[prim&(d.site_dup==0)]; sets['allDEV']=d.index
rng=np.random.default_rng(12345); B=10000
def boot(vals,idx):
    cl=E.loc[idx,'elem_cl_v1'].values; u,inv=np.unique(cl,return_inverse=True)
    S=np.bincount(inv,weights=vals.loc[idx].values); N=np.bincount(inv).astype(float)
    W=rng.multinomial(len(u),np.full(len(u),1/len(u)),size=B)
    bs=(W@S)/(W@N); return S.sum()/N.sum(), np.percentile(bs,[2.5,97.5]), len(u)
cfgs=['A','F0.125','F0.25','F0.5','B']
res=[]
for nm,idx in sets.items():
    print(f'\n== {nm}: n events {len(idx)}')
    for m in ['seqp','tool']:
        for c in cfgs:
            p,ci,nc=boot(M(m,c),idx); res.append((nm,f'{m} {c}',p,ci)); print(f'  {m:4s} {c:6s} c2={100*p:6.2f} [{100*ci[0]:6.2f},{100*ci[1]:6.2f}] ncl={nc}')
    diffs={'seqp B-A':M('seqp','B')-M('seqp','A'),'seqp B-F0.5':M('seqp','B')-M('seqp','F0.5'),'seqp F0.5-F0.25':M('seqp','F0.5')-M('seqp','F0.25'),
           'tool B-A':M('tool','B')-M('tool','A'),'seqp-tool @B':M('seqp','B')-M('tool','B'),'seqp-tool @A':M('seqp','A')-M('tool','A')}
    for k,v in diffs.items():
        p,ci,_=boot(v,idx); print(f'  DIFF {k:16s} {100*p:+6.2f} [{100*ci[0]:+6.2f},{100*ci[1]:+6.2f}]')
# ---- item 3 slopes (primary)
idx=sets['primary']
kt={c:np.mean([P[('seqp',c,s)].ktrain.iloc[0] for s in range(5)]) for c in cfgs}
nn={c:np.mean([P[('seqp',c,s)].nnew.iloc[0] for s in range(5)]) for c in cfgs}
print('\nmean ktrain',kt,'\nmean nnew',nn)
newcl={c:kt[c]-kt['A'] for c in cfgs}
for lab,den in [('total clusters',np.log2(kt['B']/kt['F0.5'])),('new clusters',np.log2(newcl['B']/newcl['F0.5'])),('nnew field',np.log2(nn['B']/nn['F0.5']) if nn['F0.5']>0 else np.nan)]:
    v=(M('seqp','B')-M('seqp','F0.5'))/den; p,ci,_=boot(v,idx)
    print(f'end slope per doubling of {lab}: log2 ratio={den:.3f}  {100*p:+.2f} pp [{100*ci[0]:+.2f},{100*ci[1]:+.2f}]')
# regression slope over F0.125..B on log2 total clusters, cluster-bootstrapped
xs=np.log2([kt[c] for c in ['F0.125','F0.25','F0.5','B']]); xc=xs-xs.mean(); wts=xc/(xc**2).sum()
v=sum(w*M('seqp',c) for w,c in zip(wts,['F0.125','F0.25','F0.5','B'])); p,ci,_=boot(v,idx)
print(f'OLS slope F0.125..B per doubling total clusters {100*p:+.2f} [{100*ci[0]:+.2f},{100*ci[1]:+.2f}]')
xs=np.log2([newcl[c] for c in ['F0.125','F0.25','F0.5','B']]); xc=xs-xs.mean(); wts=xc/(xc**2).sum()
v=sum(w*M('seqp',c) for w,c in zip(wts,['F0.125','F0.25','F0.5','B'])); p,ci,_=boot(v,idx)
print(f'OLS slope F0.125..B per doubling new clusters {100*p:+.2f} [{100*ci[0]:+.2f},{100*ci[1]:+.2f}]')
# ---- item 4 oracles (per job, per event)
print('\n== oracles')
for m in ['seqp','tool']:
  for c in cfgs:
    a=b=0;hd=0
    for s in range(5):
        x=P[(m,c,s)]; a+=((x.c2==1)&(x.orcG2==0)).sum(); b+=((x.c2==1)&(x.orcD2==0)).sum()
    print(f'  {m} {c}: c2=1&orcG2=0: {a}  c2=1&orcD2=0: {b}  (summed over 5 seeds)')
# oracle constant across seeds/cfgs?
OD=pd.concat({k:v.set_index('ev').loc[sorted(s0),'orcD2'] for k,v in P.items()},axis=1)
OG=pd.concat({k:v.set_index('ev').loc[sorted(s0),'orcG2'] for k,v in P.items()},axis=1)
print('orcD2 constant across all 50 jobs per event:',(OD.nunique(1)==1).all(),' orcG2 constant:',(OG.nunique(1)==1).all())
print('orcD2 varies across jobs within model?',{m:int((OD.loc[:,[k for k in OD.columns if k[0]==m]].nunique(1)>1).sum()) for m in ['seqp','tool']})
print('orcG2 <= orcD2 per event-job violations',int((OG>OD).sum().sum()))
print('primary oracle rates seqp A / B: orcD2',[round(M('seqp',c,'orcD2').loc[idx].mean()*100,2) for c in ['A','B']],'orcG2',[round(M('seqp',c,'orcG2').loc[idx].mean()*100,2) for c in ['A','B']])
for c in ['A','B']:
    h=pd.DataFrame({'od':M('seqp',c,'orcD2').loc[idx],'c2':M('seqp',c).loc[idx]}); h['head']=h.od*(1-h.c2)  # expected headroom (seed-avg)
    h['fam']=E.loc[idx,'family'].values; h['sp']=E.loc[idx,'species'].values
    for g in ['fam','sp']:
        t=h.groupby(g).agg(n=('c2','size'),c2=('c2','mean'),orcD2=('od','mean'),headroom_events=('head','sum')).sort_values('headroom_events',ascending=False)
        t['c2']=(t.c2*100).round(1); t['orcD2']=(t.orcD2*100).round(1); t['headroom_events']=t.headroom_events.round(2)
        print(f'-- seqp {c} headroom by {g} (top 12)\n'+t.head(12).to_string())
    print(f'   seqp {c} total headroom events (orcD2=1&c2=0, seed-avg) {h["head"].sum():.2f} of {len(h)}')
# ---- item 5 permutation null
print('\n== permutation null B-A (primary)')
for m in ['seqp','tool']:
    dlt=(M(m,'B')-M(m,'A')).loc[idx]; cl=E.loc[idx,'elem_cl_v1'].values; u,inv=np.unique(cl,return_inverse=True)
    S=np.bincount(inv,weights=dlt.values); N=len(dlt); obs=S.sum()/N
    r=np.random.default_rng(7); sg=r.choice([-1,1],size=(2000,len(u)))
    null=(sg@S)/N; pv=(1+(np.abs(null)>=abs(obs)).sum())/2001
    sg2=r.choice([-1,1],size=(2000,N)); null2=(sg2@dlt.values)/N; pv2=(1+(np.abs(null2)>=abs(obs)).sum())/2001
    print(f'  {m}: obs {100*obs:+.2f} pp; cluster sign-flip null 2.5/97.5% = {100*np.percentile(null,2.5):+.2f}/{100*np.percentile(null,97.5):+.2f}, two-sided p={pv:.4f}, obs pct={100*(null<obs).mean():.1f}; event-level flip p={pv2:.4f}')
# ---- item 6 misc
print('\n== misc')
print('DEV events with c2 seed-variance>0 (seqp B):',int((pd.concat([P[("seqp","B",s)].set_index("ev").c2 for s in range(5)],axis=1).nunique(1)>1).sum()))
print('c2<=c5 and c0<=c2 violations:',sum(int(((v.c0>v.c2)|(v.c2>v.c5)).sum()) for v in P.values()))
print('DEV cluster count primary',E.loc[idx,'elem_cl_v1'].nunique(),'max events/cluster',E.loc[idx,'elem_cl_v1'].value_counts().max())
print('DEV disputed / ncall==0 / site_dup counts',int(d.disputed.sum()),int((d.ncall==0).sum()),int(d.site_dup.sum()))
print('DEV tier',d.tier.value_counts().to_dict())
