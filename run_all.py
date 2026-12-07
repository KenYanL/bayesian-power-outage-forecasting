"""Regenerate the report by default; sampling requires explicit --refit."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refit', action='store_true', help='Repeat training preprocessing and all three MCMC fits before reporting.')
    args = parser.parse_args()
    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT / 'src'))
    if args.refit:
        subprocess.run([sys.executable, 'src/prepare_data.py'], check=True)
        from cmdstanpy import CmdStanModel, set_cmdstan_path
        if os.environ.get('CMDSTAN'):
            set_cmdstan_path(os.environ['CMDSTAN'])
        # Compile once before parallel jobs so they cannot race over one executable.
        CmdStanModel(stan_file=str(ROOT / 'models/stan/nb2_glm.stan'))
        def fit(model, scope):
            subprocess.run([sys.executable, 'src/train_models.py', model, '--scope', scope], check=True)
            status = json.loads((ROOT / 'models/status' / f'{scope}.json').read_text())
            if not status.get('diagnostics_pass'):
                raise RuntimeError(f'MCMC diagnostics failed for {scope}')
        with ThreadPoolExecutor(max_workers=3) as pool:
            jobs = [pool.submit(fit, m, s) for m, s in [('M6', 'global'), ('M8', 'DC'), ('M8', 'New_Castle')]]
            for job in jobs:
                job.result()
    from execute_notebook import execute
    execute(ROOT / 'Analysis.ipynb')
    import nbformat
    from nbconvert import HTMLExporter
    exporter = HTMLExporter()
    exporter.exclude_input = True
    exporter.exclude_input_prompt = True
    exporter.exclude_output_prompt = True
    html, _ = exporter.from_notebook_node(nbformat.read(ROOT / 'Analysis.ipynb', as_version=4))
    (ROOT / 'Analysis.html').write_text(html, encoding='utf-8')
    print('Completed: Analysis.ipynb, Analysis.html, RESULTS.md, results/tables and results/figures.', flush=True)

if __name__ == '__main__':
    main()
