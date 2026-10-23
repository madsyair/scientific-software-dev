"""The Python verification helpers pass correct code and catch broken code."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "scientific-software-dev" / "assets" / "verification"))
import verify_distribution as vd  # noqa: E402
import verify_estimator as ve  # noqa: E402

N = stats.norm
GRID = [{"loc": 0.0, "scale": 1.0}, {"loc": 3.0, "scale": 0.01}, {"loc": -50.0, "scale": 20.0}]
XS = [-3, -0.5, 0, 1.2, 4]


def rvs(size, rng, **p):
    return N.rvs(size=size, random_state=rng, **p)


def loglik(th):
    return N.logpdf(np.array([0.3, 1.1]), th[0], th[1]).sum()


def score(th):
    x = np.array([0.3, 1.1])
    return np.array([((x - th[0]) / th[1] ** 2).sum(),
                     (-1 / th[1] + (x - th[0]) ** 2 / th[1] ** 3).sum()])


def test_correct_normal_passes():
    vd.verify_density_integrates(N.pdf, GRID, ppf=N.ppf)
    vd.verify_cdf_matches_density(N.pdf, N.cdf, GRID, [-60, 2.99, 3, 3.02], ppf=N.ppf)
    vd.verify_cdf_monotone(N.cdf, GRID, np.arange(-100, 100, 0.5))
    vd.verify_quantile_inverts(N.cdf, N.ppf, GRID)
    vd.verify_log_and_tail(N.pdf, N.logpdf, N.cdf, N.sf, GRID, XS)
    vd.verify_outside_support(stats.expon.pdf, stats.expon.logpdf, [{"scale": 0.5}], [-1, -0.1])
    vd.verify_rng_ks(rvs, N.cdf, GRID)
    vd.verify_rng_moments(rvs, GRID, lambda p: p["loc"], lambda p: p["scale"] ** 2)
    vd.verify_gradient(loglik, score, [0.5, 1.3])


def test_broken_density_is_caught():
    with pytest.raises(AssertionError):
        vd.verify_density_integrates(lambda x, **p: 1.01 * N.pdf(x, **p), GRID, ppf=N.ppf)


def test_broken_gradient_is_caught():
    with pytest.raises(AssertionError):
        vd.verify_gradient(loglik, lambda th: 2 * score(th), [0.5, 1.3])


def test_narrow_density_without_split_points_is_flagged():
    # Documents why ppf matters: one quad call over (-inf, inf) misses the mass.
    with pytest.raises(AssertionError):
        vd.verify_density_integrates(N.pdf, GRID[1:2])


def test_estimator_simulation():
    sim = ve.simulate_estimator(lambda rng: rng.normal(5, 2, 30),
                                lambda d: (d.mean(), d.std(ddof=1) / np.sqrt(d.size)),
                                5.0, R=2000)
    ve.assert_estimator_ok(sim, check_coverage=False)
    assert 0.92 < sim.coverage < 0.97
    biased = ve.simulate_estimator(lambda rng: rng.normal(5, 2, 30),
                                   lambda d: (d.mean() + 0.2, None), 5.0, R=2000)
    with pytest.raises(AssertionError):
        ve.assert_estimator_ok(biased)
    assert ve.replications_for_coverage() == 1900
