# Verification helpers for probability distributions (Julia).
# Skill: scientific-software-dev (F-xx numerical verification layer).
#
# Copy to test/verify_distribution.jl and `include` it from runtests.jl.
# Requires (test extras): Test, Distributions, QuadGK, HypothesisTests, Random, Statistics.
# Works with any type implementing the Distributions.jl univariate interface
# (pdf, logpdf, cdf, ccdf, quantile, rand(rng, d, n), mean, var).
#
#   @testset "density integrates to one [FR-003, F-02]" begin
#       verify_density_integrates([MyDist(0.0, 1.0), MyDist(3.0, 0.01)])
#   end

using Test, QuadGK, HypothesisTests, Random, Statistics
using Distributions: pdf, logpdf, cdf, ccdf, quantile

const BREAK_PROBS = (1e-10, 1e-4, 0.01, 0.25, 0.5, 0.75, 0.99, 1 - 1e-4, 1 - 1e-10)

# Split points at quantiles: one quadgk call over an infinite range can miss a
# very concentrated density entirely, so integrate piecewise.
_breaks(d, lo, hi) = sort(unique(filter(b -> isfinite(b) && lo < b < hi,
                                        [quantile(d, u) for u in BREAK_PROBS])))

"""Density integrates to one for every distribution in `ds`."""
function verify_density_integrates(ds; lower=-Inf, upper=Inf, tol=1e-6)
    for d in ds
        val, err = quadgk(x -> pdf(d, x), lower, _breaks(d, lower, upper)..., upper; rtol=1e-10)
        @test abs(val - 1) < max(tol, 10err)
    end
end

"""CDF equals the integral of the density from `lower`."""
function verify_cdf_matches_density(ds, xs; lower=-Inf, tol=1e-7)
    for d in ds, x in xs
        num, _ = quadgk(t -> pdf(d, t), lower, _breaks(d, lower, x)..., x; rtol=1e-10)
        @test abs(num - cdf(d, x)) < tol
    end
end

"""Quantile inverts the CDF: cdf(quantile(u)) ≈ u."""
function verify_quantile_inverts(ds;
        probs=(1e-10, 1e-6, 1e-3, 0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99, 0.999, 1 - 1e-6),
        tol=1e-8)
    for d in ds, u in probs
        back = cdf(d, quantile(d, u))
        @test abs(back - u) / max(u, 1e-300) < tol || abs(back - u) < 1e-14
    end
end

"""logpdf ≈ log(pdf) and cdf + ccdf ≈ 1 where the plain form is accurate."""
function verify_log_and_tail(ds, xs; tol=1e-10)
    for d in ds, x in xs
        p = pdf(d, x)
        p > 1e-300 && @test isapprox(logpdf(d, x), log(p); rtol=tol)
        @test isapprox(cdf(d, x) + ccdf(d, x), 1; rtol=tol)
    end
end

"""Density is 0 and logpdf is -Inf outside the support."""
function verify_outside_support(ds, outside)
    for d in ds, x in outside
        @test pdf(d, x) == 0
        @test logpdf(d, x) == -Inf
    end
end

"""Random generator matches the CDF (exact one-sample KS; gross-error detector)."""
function verify_rng_ks(ds; n=10_000, alpha=1e-4, seed=20261023)
    for d in ds
        x = rand(Xoshiro(seed), d, n)
        @test pvalue(ExactOneSampleKSTest(x, d)) > alpha / length(ds)
    end
end

"""Sample mean/variance agree with mean(d)/var(d) within k * MCSE."""
function verify_rng_moments(ds; n=100_000, k=4, seed=20261023)
    for d in ds
        x = rand(Xoshiro(seed), d, n)
        mu, v = mean(d), var(d)
        m4 = mean((x .- mean(x)) .^ 4)
        @test abs(mean(x) - mu) < k * sqrt(v / n)
        @test abs(var(x) - v) < k * sqrt(max(m4 - var(x)^2, 0) / n) + 1e-12
    end
end

"""Analytic gradient equals a central finite-difference gradient."""
function verify_gradient(f, gradf, θ::AbstractVector; tol=1e-6)
    h = 1e-5 .* max.(abs.(θ), 1)
    num = map(eachindex(θ)) do i
        e = zeros(length(θ)); e[i] = h[i]
        (f(θ .+ e) - f(θ .- e)) / (2h[i])
    end
    ana = gradf(θ)
    @test all(abs.(num .- ana) ./ max.(abs.(num), 1) .< tol)
end

"""Compare against a high-precision reference, e.g. `x -> f(big(x))`."""
function verify_against_reference(f, ref, xs; tol=1e-12)
    for x in xs
        a, b = f(x), Float64(ref(x))
        @test a == b || abs(a - b) / max(abs(b), floatmin(Float64)) < tol
    end
end
