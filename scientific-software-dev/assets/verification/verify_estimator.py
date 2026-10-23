"""Simulation-study helpers for estimators.

Skill: scientific-software-dev. Performance measures and Monte Carlo standard
errors follow Morris, White & Crowther (2019), Statistics in Medicine 38(11).
Keep heavy simulations in harness/02-math/scripts/; use a small R in unit
tests and mark them ``@pytest.mark.slow`` when they take more than a second.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class SimResult:
    """Performance measures of one estimator with their MCSEs."""

    n_ok: int
    bias: float
    mcse_bias: float
    emp_se: float
    mcse_emp_se: float
    rmse: float
    coverage: float | None = None
    mcse_coverage: float | None = None
    model_se: float | None = None
    rel_err_model_se: float | None = None


def simulate_estimator(
    gen_data: Callable[[np.random.Generator], Any],
    estimator: Callable[[Any], tuple[float, float | None]],
    truth: float, R: int = 1000, seed: int = 20261023, level: float = 0.95,
) -> SimResult:
    """Run a reproducible simulation study.

    ``gen_data(rng)`` returns one data set; ``estimator(data)`` returns
    ``(estimate, standard_error_or_None)``.
    """
    rng = np.random.default_rng(seed)
    z = stats.norm.ppf(1 - (1 - level) / 2)
    est = np.empty(R)
    se = np.empty(R)
    for r in range(R):
        e, s = estimator(gen_data(rng))
        est[r] = e
        se[r] = np.nan if s is None else s
    ok = np.isfinite(est)
    est, se = est[ok], se[ok]
    n = est.size
    emp_se = float(est.std(ddof=1))
    kw: dict[str, Any] = {}
    if np.all(np.isfinite(se)):
        cover = float(np.mean((est - z * se <= truth) & (truth <= est + z * se)))
        model_se = float(np.sqrt(np.mean(se**2)))
        kw = {
            "coverage": cover,
            "mcse_coverage": float(np.sqrt(cover * (1 - cover) / n)),
            "model_se": model_se,
            "rel_err_model_se": model_se / emp_se - 1,
        }
    return SimResult(
        n_ok=n,
        bias=float(est.mean() - truth),
        mcse_bias=float(emp_se / np.sqrt(n)),
        emp_se=emp_se,
        mcse_emp_se=float(emp_se / np.sqrt(2 * (n - 1))),
        rmse=float(np.sqrt(np.mean((est - truth) ** 2))),
        **kw,
    )


def assert_estimator_ok(sim: SimResult, level: float = 0.95, k: float = 4.0,
                        check_bias: bool = True, check_coverage: bool = True) -> None:
    """Unbiasedness and nominal coverage within k * MCSE."""
    if check_bias:
        assert abs(sim.bias) < k * sim.mcse_bias, (
            f"bias {sim.bias:.4g}, MCSE {sim.mcse_bias:.4g}")
    if check_coverage and sim.coverage is not None:
        mcse = np.sqrt(level * (1 - level) / sim.n_ok)
        assert abs(sim.coverage - level) < k * mcse, (
            f"coverage {sim.coverage:.4f} vs {level} (MCSE {mcse:.4f})")


def replications_for_coverage(target_mcse: float = 0.005, level: float = 0.95) -> int:
    """Smallest R giving the target MCSE for coverage."""
    return int(np.ceil(level * (1 - level) / target_mcse**2 - 1e-9))
