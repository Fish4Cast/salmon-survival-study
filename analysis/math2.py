import csv,json,itertools,numpy as np,math,datetime as dt
import os
H=os.path.dirname(os.path.abspath(__file__))+'/'
Y={int(r['smolt year']):r for r in csv.DictReader(open(H+'ocean_years.csv'))}
sn=json.load(open(H+'snake_sar.json'))
S={'C':{int(y):v for y,v in sn['Spring/summer Chinook']['series'].items() if int(y)<=2023},'S':{int(y):v for y,v in sn['Steelhead']['series'].items() if int(y)<=2023}}
col=lambda k:{y:float(r[k]) for y,r in Y.items() if r.get(k)}
cand={'PDO':col('PDO prior Dec-Mar'),'T':col('LWG water temp Apr15-Jun15 (C)'),'J':col('June yearling Chinook catch (JSOES)'),'C':col('Southern copepods May-Sep'),
'Hab':col('Habitat compression OR/WA May-Sep'),'N':col('Northern copepods May-Sep'),'MHW':col('Marine heatwave area May-Sep (M km2)'),'Flow':col('LWG flow Apr15-Jun15 (kcfs)'),
'PDOs':col('PDO May-Sep'),'Upw':col('Upwelling 45N Apr-Jun')}
def fitp(X,y): b,*_=np.linalg.lstsq(X,y,rcond=None); return b
for sp,chosen in (('C',('J','C')),('S',('C','T'))):
    s=S[sp]
    ys=sorted(set(s).intersection(*[set(v) for v in cand.values()]))  # common years for all
    y=np.log([s[q] for q in ys])
    # plain LOO of chosen on these years
    X=np.array([[1]+[cand[k][q] for k in chosen] for q in ys])
    pe=[];pe_sel=[];picks={}
    for i in range(len(ys)):
        m=np.ones(len(ys),bool);m[i]=False
        b=fitp(X[m],y[m]); pe.append(y[i]-X[i]@b)
        best=None
        for combo in list(itertools.combinations(cand,1))+list(itertools.combinations(cand,2)):
            Xc=np.array([[1]+[cand[k][q] for k in combo] for q in ys])
            bc=fitp(Xc[m],y[m]); r=y[m]-Xc[m]@bc; sse=r@r
            if best is None or sse<best[0]: best=(sse,combo,Xc,bc)
        picks[best[1]]=picks.get(best[1],0)+1
        pe_sel.append(y[i]-best[2][i]@best[3])
    tss=((y-y.mean())**2).sum()
    print(sp,'common years',ys[0],ys[-1],len(ys),'LOO chosen',round(1-np.sum(np.square(pe))/tss,2),'LOO with selection',round(1-np.sum(np.square(pe_sel))/tss,2),'picks',picks)
# median vs mean backtransform on full-data tiers (LOO)
for sp,chosen in (('C',('J','C')),('S',('C','T'))):
    s=S[sp]; ys=sorted(set(s).intersection(*[set(cand[k]) for k in chosen]))
    X=np.array([[1]+[cand[k][q] for k in chosen] for q in ys]); y=np.log([s[q] for q in ys]); a=np.array([s[q] for q in ys])
    med=[];mean=[]
    for i in range(len(ys)):
        m=np.ones(len(ys),bool);m[i]=False; b=fitp(X[m],y[m]); r=y[m]-X[m]@b; sd2=r@r/(m.sum()-X.shape[1])
        med.append(math.exp(X[i]@b)); mean.append(math.exp(X[i]@b+sd2/2))
    med=np.array(med);mean=np.array(mean)
    print(sp,'share actual above median fcst',round(np.mean(a>med),2),'above mean fcst',round(np.mean(a>mean),2),
      'arith bias median',round(np.mean(a-med),3),'mean',round(np.mean(a-mean),3),'MAE med',round(np.mean(abs(a-med)),3),'mean',round(np.mean(abs(a-mean)),3),
      'log bias', round(np.mean(np.log(a/med)),3), 'mean/median ratio', round(float(np.mean(mean/med)),3))
# LMG ocean share
def r2(sp,ks):
    s=S[sp]; ys=sorted(set(s).intersection(*[set(cand[k]) for k in ks])); X=np.array([[1]+[cand[k][q] for k in ks] for q in ys]); y=np.log([s[q] for q in ys]); b=fitp(X,y); r=y-X@b; return 1-r@r/((y-y.mean())**2).sum()
ysS=None
a,bb,ab=r2('S',['C']),r2('S',['T']),r2('S',['C','T']); print('steelhead LMG ocean',round(((a)+(ab-bb))/2,3),'temp',round((bb+(ab-a))/2,3),'total',round(ab,3))
