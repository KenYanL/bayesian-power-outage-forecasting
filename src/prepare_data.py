"""Refit preprocessing on every training row; preserve the original feature contract."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
P = json.loads((ROOT / 'models/predictors.json').read_text())['predictors']
assert len(P) == 11 and not any('observed' in c or 'missing' in c for c in P)
DATA_FILES = {'train': 'train_2015_2020.csv', 'test_2021': 'test_2021.csv', 'test_2022': 'test_2022.csv'}
datasets = {s: pd.read_csv(ROOT / 'data' / name) for s, name in DATA_FILES.items()}
pipeline = Pipeline([('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler())])
pipeline.fit(datasets['train'][P])
joblib.dump(pipeline, ROOT / 'models/preprocessing.joblib')
audit = []
for split, frame in datasets.items():
    frame = frame.drop(columns=['outage_lag_observed'], errors='ignore')
    assert frame.row_id.is_unique
    assert frame.target_next_hour.notna().all()
    assert (frame.target_next_hour >= 0).all()
    assert np.equal(frame.target_next_hour, np.floor(frame.target_next_hour)).all()
    assert frame.loc[frame.target_observed.eq(0), 'target_next_hour'].eq(0).all()
    assert np.allclose(frame.outage_lag_log, np.log1p(frame.outage_lag_raw))
    assert (pd.to_datetime(frame.target_timestamp)-pd.to_datetime(frame.predictor_timestamp)).eq(pd.Timedelta(hours=1)).all()
    frame['train_eligible'] = int(split == 'train')
    frame.to_csv(ROOT / 'data' / DATA_FILES[split], index=False)
    matrix = pipeline.transform(frame[P])
    assert np.isfinite(matrix).all()
    pd.DataFrame(matrix, columns=P).to_csv(ROOT / 'data/model_matrices' / f'X_{split}.csv', index=False)
    audit.append({'split': split, 'rows': len(frame), 'zero_targets': int(frame.target_next_hour.eq(0).sum()), 'originally_observed_targets': int(frame.target_observed.sum()), 'rows_used': len(frame)})
pd.DataFrame(audit).to_csv(ROOT / 'documentation/row_audit.csv', index=False)
print(pd.DataFrame(audit).to_string(index=False))
