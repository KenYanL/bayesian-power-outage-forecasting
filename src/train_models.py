"""Fit the three independent NB2 regressions in the final analysis."""
from pathlib import Path
import argparse,json,time,traceback,os,hashlib,re
import numpy as np,pandas as pd
from cmdstanpy import CmdStanModel,set_cmdstan_path
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'models'
if os.environ.get('CMDSTAN'):
 set_cmdstan_path(os.environ['CMDSTAN'])
P=json.loads((OUT/'predictors.json').read_text())['predictors']
MODELS={'M6':('nb2_glm','global'),'M8':('nb2_glm','county')}
def load(split):
 d=pd.read_csv(ROOT/'data'/'train_2015_2020.csv');x=pd.read_csv(ROOT/'data/model_matrices'/f'X_{split}.csv')
 assert x.columns.tolist()==P and len(x)==len(d)
 return d,x.to_numpy(float),d.target_next_hour.to_numpy(dtype=int)
def run(mid,stage='development',coefficient_scale=1.,log_phi_scale=1.5,scope_filter=None):
 name,pooling=MODELS[mid]
 train=load('train')
 d,x,y=train
 eligible=np.ones(len(d),dtype=bool)
 scopes=['global'] if pooling=='global' else ['DC','New_Castle']
 if scope_filter is not None:
  assert scope_filter in scopes
  scopes=[scope_filter]
 assert len(P)==11 and not any('observed' in c or 'missing' in c for c in P)
 all_status=[]
 executable=OUT/'stan'/name
 model=CmdStanModel(stan_file=str(OUT/'stan'/f'{name}.stan'),exe_file=str(executable) if executable.exists() else None)
 for scope in scopes:
  mask=eligible & (np.ones(len(d),bool) if scope=='global' else d.county.eq(scope).to_numpy())
  yy=y[mask];xx=x[mask]
  data={'N':len(yy),'K':len(P),'X':xx,'y':yy,'intercept_center':float(np.log(yy.mean()+1)),
        'intercept_scale':2.,'coefficient_scale':float(coefficient_scale)}
  if name=='nb2_glm':data['log_phi_scale']=float(log_phi_scale)
  tag=f'{mid}_{stage}_{scope}_prior{coefficient_scale:g}'+(f'_phi{log_phi_scale:g}' if name=='nb2_glm' and log_phi_scale!=1.5 else '');folder=OUT/'posteriors'/tag;folder.mkdir(parents=True,exist_ok=True)
  status={'model':mid,'stage':stage,'scope':scope,'rows':len(yy),'prior_scale':coefficient_scale,'status':'started','predictors':P,'n_predictors':len(P),'observation_indicator_included':False,'zero_filled_targets_included':True,'input_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'data/train_2015_2020.csv',OUT/'preprocessing.joblib',ROOT/'data/model_matrices/X_train.csv']}}
  (OUT/'status'/f'{scope}.json').write_text(json.dumps(status,indent=2))
  t=time.time()
  try:
   warmup=1000
   draws=1000
   accept=.95
   fit=model.sample(data=data,chains=4,parallel_chains=2,iter_warmup=warmup,iter_sampling=draws,
                    seed=5870,adapt_delta=accept,max_treedepth=12,show_progress=False,output_dir=str(folder))
   summ=fit.summary();summ.to_csv(OUT/f'{tag}_posterior_summary.csv')
   method=fit.method_variables();div=int(np.sum(method.get('divergent__',0)));depth=int(np.sum(method.get('treedepth__',0)>=12))
   chain_seconds=sum(float(re.search(r'([0-9.eE+\-]+) seconds \(Total\)',Path(z).read_text()).group(1)) for z in fit.runset.csv_files)
   status.update(status='completed',seconds=chain_seconds,timing_definition='sum of four chain job durations',diagnostics_method='CmdStan summary: rank-normalized split Rhat, bulk ESS and tail ESS',max_rhat=float(summ.R_hat.max()),
                 min_ess_bulk=float(summ.ESS_bulk.min()),min_ess_tail=float(summ.ESS_tail.min()),
                 divergences=div,treedepth_warnings=depth,csv_files=[str(Path(z).relative_to(ROOT)) for z in fit.runset.csv_files])
   status['diagnostics_pass']=bool(status['max_rhat']<1.01 and status['min_ess_bulk']>=400 and status['min_ess_tail']>=400 and div==0 and depth==0)
  except Exception as exc:
   status.update(status='failed',seconds=time.time()-t,error=repr(exc),traceback=traceback.format_exc()[-4000:])
  (OUT/'status'/f'{scope}.json').write_text(json.dumps(status,indent=2));print(status,flush=True);all_status.append(status)
  if status['status']!='completed' or not status.get('diagnostics_pass',False):raise RuntimeError(status)
 return all_status
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('model',choices=MODELS);ap.add_argument('--scope',choices=['global','DC','New_Castle']);ap.add_argument('--stage',choices=['development'],default='development');ap.add_argument('--prior-scale',type=float,default=1.);ap.add_argument('--log-phi-scale',type=float,default=1.5);args=ap.parse_args()
 run(args.model,args.stage,args.prior_scale,args.log_phi_scale,args.scope)
