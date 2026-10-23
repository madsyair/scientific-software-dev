"""Verification helpers for probability distributions.

Skill: scientific-software-dev (F-xx numerical verification layer).
Copy to ``tests/verify_distribution.py`` and import it from tests. Each helper
raises ``AssertionError`` with an informative message, so it works with pytest.
Tag every test with its FR/F-xx IDs, e.g.::

    def test_density_integrates_to_one():  # FR-003, F-02
        verify_density_integrates(mydist.pdf, PARAM_GRID)

``params`` is always a sequence of dicts of keyword arguments, e.g.
``[{"loc": 0.0, "scale": 1.0}, {"loc": 3.0, "scale": 0.01}]``.
Requires numpy and scipy.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Any

import numpy as np
from scipy import integrate, stats

Params = Sequence[Mapping[str, Any]]


def _label(p: Mapping[str, Any]) -> str:
    return ", ".join(f"{k}={v}" for k, v in p.items())


_BREAK_PROBS = (1e-10, 1e-4, 0.01, 0.25, 0.5, 0.75, 0.99, 1 - 1e-4, 1 - 1e-10)


def _breaks(ppf: Callable[..., Any] | None, p: Mapping[str, Any]) -> list[float]:
    """Interior split points from a quantile function (or none)."""
    if ppf is None:
        return []
    b = np.asarray(ppf(np.asarray(_BREAK_PROBS), **p), dtype=float)
    return [float(v) for v in b[np.isfinite(b)]]


def _integrate(f: Callable[[float], float], lower: float, upper: float,
               breaks: Sequence[float] = ()) -> tuple[float, float]:
    """Piecewise adaptive quadrature.

    Integrating a narrow density over an infinite range in one call can return
    ~0 because the quadrature never samples the mass; splitting at quantiles
    avoids that.
    """
    pts = sorted({lower, upper, *[b for b in breaks if lower < b < upper]})
    val = err = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        v, e = integrate.quad(f, a, b, epsrel=1e-10, limit=2000)
        val += v
        err += e
    return val, err


def verify_density_integrates(
    pdf: Callable[..., Any], params: Params, lower: float = -np.inf,
    upper: float = np.inf, tol: float = 1e-6,
    ppf: Callable[..., Any] | None = None,
) -> None:
    """Density integrates to one for every parameter set.

    Pass ``ppf`` (the package's own is fine: it only moves split points) so
    concentrated densities are integrated piecewise.
    """
    for p in params:
        val, err = _integrate(lambda x: float(pdf(x, **p)), lower, upper,
                              _breaks(ppf, p))
        assert abs(val - 1.0) < max(tol, 10 * err), (
            f"integral={val:.12g} (quad err {err:.3g}) at {_label(p)}")


def verify_cdf_matches_density(
    pdf: Callable[..., Any], cdf: Callable[..., Any], params: Params,
    xs: Sequence[float], lower: float = -np.inf, tol: float = 1e-7,
    ppf: Callable[..., Any] | None = None,
) -> None:
    """CDF equals the integral of the density from the lower support bound."""
    for p in params:
        br = _breaks(ppf, p)
        for x in xs:
            num, _ = _integrate(lambda t: float(pdf(t, **p)), lower, x, br)
            ana = float(cdf(x, **p))
            assert abs(num - ana) < tol, (
                f"P(X<={x}): integral {num:.12g} vs cdf {ana:.12g} at {_label(p)}")


def verify_cdf_monotone(cdf: Callable[..., Any], params: Params,
                        xs: Sequence[float]) -> None:
    """CDF is non-decreasing and lies in [0, 1]."""
    grid = np.sort(np.asarray(xs, dtype=float))
    for p in params:
        v = np.asarray(cdf(grid, **p))
        assert np.all(np.diff(v) >= -1e-15), f"cdf not monotone at {_label(p)}"
        assert np.all((v >= 0) & (v <= 1)), f"cdf outside [0,1] at {_label(p)}"


def verify_quantile_inverts(
    cdf: Callable[..., Any], ppf: Callable[..., Any], params: Params,
    probs: Sequence[float] = (1e-10, 1e-6, 1e-3, 0.01, 0.1, 0.25, 0.5, 0.75,
                              0.9, 0.99, 0.999, 1 - 1e-6),
    tol: float = 1e-8,
) -> None:
    """Quantile function inverts the CDF: cdf(ppf(u)) == u."""
    u = np.asarray(probs, dtype=float)
    for p in params:
        back = np.asarray(cdf(ppf(u, **p), **p))
        rel = np.abs(back - u) / np.maximum(u, 1e-300)
        ok = (rel < tol) | (np.abs(back - u) < 1e-14)
        assert np.all(ok), f"max rel err {rel.max():.3g} at {_label(p)}"


def verify_log_and_tail(
    pdf: Callable[..., Any], logpdf: Callable[..., Any],
    cdf: Callable[..., Any], sf: Callable[..., Any], params: Params,
    xs: Sequence[float], tol: float = 1e-10,
) -> None:
    """logpdf == log(pdf) and cdf + sf == 1 where the plain form is accurate."""
    x = np.asarray(xs, dtype=float)
    for p in params:
        d = np.asarray(pdf(x, **p))
        ok = d > 1e-300
        np.testing.assert_allclose(np.asarray(logpdf(x, **p))[ok], np.log(d[ok]),
                                   rtol=tol, err_msg=f"logpdf at {_label(p)}")
        total = np.asarray(cdf(x, **p)) + np.asarray(sf(x, **p))
        np.testing.assert_allclose(total, 1.0, rtol=tol,
                                   err_msg=f"cdf + sf at {_label(p)}")


def verify_outside_support(pdf: Callable[..., Any], logpdf: Callable[..., Any],
                           params: Params, outside: Sequence[float]) -> None:
    """Density is exactly 0 (logpdf -inf) outside the support."""
    x = np.asarray(outside, dtype=float)
    for p in params:
        assert np.all(np.asarray(pdf(x, **p)) == 0), f"pdf != 0 at {_label(p)}"
        assert np.all(np.asarray(logpdf(x, **p)) == -np.inf), (
            f"logpdf != -inf at {_label(p)}")


def verify_rng_ks(
    rvs: Callable[..., Any], cdf: Callable[..., Any], params: Params,
    n: int = 10_000, alpha: float = 1e-4, seed: int = 20261023,
) -> None:
    """Random generator matches the CDF (KS test; gross-error detector).

    ``rvs(size=n, rng=generator, **p)`` must accept a numpy Generator.
    """
    for p in params:
        rng = np.random.default_rng(seed)
        x = np.asarray(rvs(size=n, rng=rng, **p))
        res = stats.kstest(x, lambda q: cdf(q, **p))
        assert res.pvalue > alpha / len(params), (
            f"KS p={res.pvalue:.3g} at {_label(p)}")


def verify_rng_moments(
    rvs: Callable[..., Any], params: Params,
    mean_fun: Callable[[Mapping[str, Any]], float],
    var_fun: Callable[[Mapping[str, Any]], float],
    n: int = 100_000, k: float = 4.0, seed: int = 20261023,
) -> None:
    """Sample mean/variance agree with analytic moments within k * MCSE."""
    for p in params:
        rng = np.random.default_rng(seed)
        x = np.asarray(rvs(size=n, rng=rng, **p), dtype=float)
        mu, v = mean_fun(p), var_fun(p)
        mcse_mean = np.sqrt(v / n)
        m4 = np.mean((x - x.mean()) ** 4)
        mcse_var = np.sqrt(max(m4 - x.var(ddof=1) ** 2, 0.0) / n)
        assert abs(x.mean() - mu) < k * mcse_mean, (
            f"mean {x.mean():.6g} vs {mu:.6g} at {_label(p)}")
        assert abs(x.var(ddof=1) - v) < k * mcse_var + 1e-12, (
            f"var {x.var(ddof=1):.6g} vs {v:.6g} at {_label(p)}")


def verify_gradient(fun: Callable[[np.ndarray], float],
                    grad_fun: Callable[[np.ndarray], np.ndarray],
                    theta: Sequence[float], tol: float = 1e-6) -> None:
    """Analytic gradient equals a central finite-difference gradient."""
    th = np.asarray(theta, dtype=float)
    h = 1e-5 * np.maximum(np.abs(th), 1.0)
    num = np.empty_like(th)
    for i in range(th.size):
        e = np.zeros_like(th)
        e[i] = h[i]
        num[i] = (fun(th + e) - fun(th - e)) / (2 * h[i])
    ana = np.asarray(grad_fun(th), dtype=float)
    rel = np.abs(num - ana) / np.maximum(np.abs(num), 1.0)
    assert np.all(rel < tol), f"max rel gradient err {rel.max():.3g}"


def verify_against_reference(fun: Callable[..., Any], ref_fun: Callable[..., Any],
                             params: Params, xs: Sequence[float],
                             tol: float = 1e-12) -> None:
    """Compare against an independent or high-precision reference."""
    x = np.asarray(xs, dtype=float)
    for p in params:
        a = np.asarray(fun(x, **p), dtype=float)
        b = np.asarray(ref_fun(x, **p), dtype=float)
        rel = np.abs(a - b) / np.maximum(np.abs(b), np.finfo(float).tiny)
        assert np.all((rel < tol) | (a == b)), (
            f"max rel err {rel.max():.3g} at {_label(p)}")
