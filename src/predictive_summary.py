"""Summaries of the NB2 posterior predictive mixture, using every saved draw."""
import numpy as np
from pathlib import Path
import hashlib
import os
from scipy.special import logsumexp
from scipy.stats import nbinom


def mixture_median(mu, phi):
    """Smallest nonnegative integer k with mean_s P(Y <= k | draw s) >= 0.5."""
    shape = np.asarray(phi)[:, None]
    probability = shape / (shape + mu)
    zero_cdf = np.exp(shape * np.log(probability)).mean(axis=0)
    median = np.zeros(mu.shape[1], dtype=np.int64)
    positive = np.flatnonzero(zero_cdf < 0.5)
    if not len(positive):
        return median
    p = probability[:, positive]
    lo = np.zeros(len(positive), dtype=np.int64)
    hi = np.maximum(1, np.ceil(2 * mu[:, positive].mean(axis=0)).astype(np.int64))
    assert np.all(nbinom.cdf(hi[None, :], shape, p).mean(axis=0) >= 0.5)
    while np.any(hi - lo > 1):
        active = np.flatnonzero(hi - lo > 1)
        mid = lo[active] + (hi[active] - lo[active]) // 2
        cdf = nbinom.cdf(mid[None, :], shape, p[:, active]).mean(axis=0)
        upper = cdf >= 0.5
        hi[active[upper]] = mid[upper]
        lo[active[~upper]] = mid[~upper]
    median[positive] = hi
    # Certify the defining inequalities, rather than relying on Monte Carlo prediction draws.
    assert np.all(nbinom.cdf(hi[None, :], shape, p).mean(axis=0) >= 0.5)
    assert np.all(nbinom.cdf((hi - 1)[None, :], shape, p).mean(axis=0) < 0.5)
    return median


def posterior_predict(frame, X, y, batch_size=128, cache_path=None):
    beta0 = frame.beta0.to_numpy(dtype=float)
    beta = frame[[f'beta.{j}' for j in range(1, X.shape[1] + 1)]].to_numpy(dtype=float)
    phi = frame.phi.to_numpy(dtype=float)
    digest = hashlib.sha256(Path(__file__).read_bytes())
    for array in [beta0, beta, phi, X, y]:
        array = np.ascontiguousarray(array)
        digest.update(str((array.shape, array.dtype)).encode())
        digest.update(array.tobytes())
    key = digest.hexdigest()
    if cache_path is not None and Path(cache_path).exists():
        with np.load(cache_path, allow_pickle=False) as cache:
            if str(cache['key']) == key:
                print(f'Using verified predictive summaries: {cache_path}', flush=True)
                return cache['means'], cache['medians'], cache['log_density']
    means = np.empty(len(X), dtype=float)
    medians = np.empty(len(X), dtype=np.int64)
    log_density = np.empty(len(X), dtype=float)
    for start in range(0, len(X), batch_size):
        stop = min(start + batch_size, len(X))
        eta = beta0[:, None] + beta @ X[start:stop].T
        if not np.isfinite(eta).all() or np.max(eta) > 700:
            raise FloatingPointError('Non-finite or overflowing linear predictor')
        mu = np.exp(eta)
        means[start:stop] = mu.mean(axis=0)
        medians[start:stop] = mixture_median(mu, phi)
        shape = phi[:, None]
        log_terms = nbinom.logpmf(y[start:stop][None, :], shape, shape / (shape + mu))
        log_density[start:stop] = logsumexp(log_terms, axis=0) - np.log(len(frame))
        if start % (batch_size * 20) == 0:
            print(f'Posterior predictive summaries: {stop:,}/{len(X):,}', flush=True)
    assert np.isfinite(means).all() and np.isfinite(log_density).all()
    if cache_path is not None:
        path = Path(cache_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(f'.{os.getpid()}.tmp')
        with temporary.open('wb') as stream:
            np.savez_compressed(stream, key=key, means=means, medians=medians, log_density=log_density)
        temporary.replace(path)
    return means, medians, log_density
