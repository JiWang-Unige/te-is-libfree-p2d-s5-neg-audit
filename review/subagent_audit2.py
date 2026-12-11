import pandas as pd, numpy as np, glob, os
D='./audit_sub/data'
ev=pd.read_csv(f'{D}/comb/events.tsv',sep='\t',dtype=str,keep_default_na=False).set_index('ev')
P={tuple(os.path.basename(f)[5:-4].split('_')):pd.read_csv(f,sep='\t',dtype={'ev':str}).set_index('ev') for f in glob.glob(f'{D}/preds/pred_*.tsv')}
ids=sorted(P[('seqp','A','s0')].index); prim=[i for i in ids if ev.loc[i,'resL']!='unresolved' and ev.loc[i,'resR']!='unresolved']
M=lambda m,c,col='c2': pd.concat([P[(m,c,f's{s}')][col] for s in range(5)],axis=1).mean(axis=1)
for m in ['seqp','tool']:
    d=(M(m,'B')-M(m,'A')).loc[prim]; cl=ev.loc[prim,'elem_cl_v1']
    S=d.groupby(cl.values).sum(); nz=S[S!=0]
    print(m,'events changed',int((d!=0).sum()),'(+',int((d>0).sum()),'-',int((d<0).sum()),') clusters nonzero',len(nz),nz.round(2).to_dict())
    # exact sign-flip distribution
    import itertools
    v=nz.values; vals=np.array([np.dot(s,v) for s in itertools.product([-1,1],repeat=len(v))])/len(prim)
    obs=d.sum()/len(prim); pt=(np.abs(vals)>=abs(obs)-1e-12).mean(); mid=(np.abs(vals)>abs(obs)+1e-12).mean()+0.5*(np.isclose(np.abs(vals),abs(obs))).mean()
    print('  exact cluster sign-flip two-sided p',round(pt,4),'mid-p',round(mid,4),'one-sided P(null<=obs)',round((vals<=obs+1e-12).mean(),4))
    # changed events detail
    t=pd.DataFrame({'d':d[d!=0],'cl':cl[d!=0],'fam':ev.loc[d[d!=0].index,'family'],'sp':ev.loc[d[d!=0].index,'species']}); print(t.sort_values('cl').to_string())
for k in [('seqp','A'),('seqp','B'),('tool','A'),('tool','B')]:
    print(k,'sec per seed',[P[(k[0],k[1],f's{s}')].sec.iloc[0] for s in range(5)],'all cols identical across seeds',all(P[(k[0],k[1],f's{s}')].drop(columns='sec').equals(P[(k[0],k[1],'s0')].drop(columns='sec')) for s in range(5)))
x=P[('tool','F0.25','s0')]
print('tool F0.25 c2=1&orcG2=0 over seeds',sum(int(((P[('tool','F0.25',f's{s}')].c2==1)&(P[('tool','F0.25',f's{s}')].orcG2==0)).sum()) for s in range(5)))
# c2 events where seqp correct but orcG2=0 (seed-avg, primary)
for c in ['A','B']:
    a=M('seqp',c).loc[prim]; g=M('seqp',c,'orcG2').loc[prim]; print('seqp',c,'events c2>0 & orcG2=0:',int(((a>0)&(g==0)).sum()),' orcD2=1&c2=0 ',int(((M('seqp',c,'orcD2').loc[prim]==1)&(a==0)).sum()))
# DEV species overlap with training species
dev=ev[ev.source=='D-NEW-DEV']; tr=ev[(ev.arm_A_train=='1')|(ev.arm_B_extra_train=='1')]
print('DEV species',dev.species.nunique(),'also in training species',len(set(dev.species)&set(tr.species)), 'blank species in DEV',(dev.species=='').sum())
print('fold_v1 DEV',dev.fold_v1.value_counts().to_dict())
