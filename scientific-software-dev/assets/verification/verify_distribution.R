# Verification helpers for probability distributions
# (skill: scientific-software-dev; F-xx numerical verification layer).
#
# Requires testthat and withr (add both to Suggests in DESCRIPTION).
# Copy to tests/testthat/helper-verify_distribution.R. testthat sources files
# named helper-*.R automatically. Each helper raises testthat expectations, so
# call it inside test_that() and tag the test with its FR/F-xx IDs, e.g.
#
#   # FR-003, F-02
#   test_that("dnn integrates to one over parameter grid [F-02]", {
#     verify_density_integrates(dnn, param_grid)
#   })
#
# `params` is always a list of named parameter lists, e.g.
#   list(list(mean = 0, sd = 1), list(mean = 3, sd = 0.01))

.vd_label <- function(p) {
  paste(names(p), unlist(p), sep = "=", collapse = ", ")
}

.vd_call <- function(fun, x, p, ...) {
  do.call(fun, c(list(x), p, list(...)))
}

# Piecewise adaptive quadrature. Integrating a narrow density over an infinite
# range in one call can silently return 0 (the quadrature never "sees" the
# mass), so split the range at interior points such as quantiles.
.vd_integrate <- function(f, lower, upper, breaks = NULL) {
  pts <- sort(unique(c(lower, breaks[breaks > lower & breaks < upper], upper)))
  val <- 0
  err <- 0
  for (i in seq_len(length(pts) - 1L)) {
    r <- stats::integrate(f, pts[i], pts[i + 1L], rel.tol = 1e-10,
                          subdivisions = 2000L, stop.on.error = FALSE)
    val <- val + r$value
    err <- err + r$abs.error
  }
  list(value = val, abs.error = err)
}

# Interior split points from a quantile function (or NULL).
.vd_breaks <- function(qfun, p,
                       probs = c(1e-10, 1e-4, 0.01, 0.25, 0.5, 0.75, 0.99,
                                 1 - 1e-4, 1 - 1e-10)) {
  if (is.null(qfun)) return(NULL)
  b <- .vd_call(qfun, probs, p)
  b[is.finite(b)]
}

#' Density integrates to one for every parameter set.
#' Supply qfun (the package's own quantile function is fine here; a wrong
#' quantile only moves the split points) so narrow densities are integrated
#' piecewise. Without it, a very concentrated density may wrongly fail.
verify_density_integrates <- function(dfun, params, lower = -Inf, upper = Inf,
                                      tol = 1e-6, qfun = NULL) {
  for (p in params) {
    res <- .vd_integrate(function(x) .vd_call(dfun, x, p), lower, upper,
                         .vd_breaks(qfun, p))
    err <- abs(res$value - 1)
    testthat::expect_true(
      err < max(tol, 10 * res$abs.error),
      info = sprintf("integral = %.12g (|err| = %.3g, quad err = %.3g) at %s",
                     res$value, err, res$abs.error, .vd_label(p))
    )
  }
  invisible(TRUE)
}

#' CDF equals the integral of the density from the lower support bound.
verify_cdf_matches_density <- function(dfun, pfun, params, xs, lower = -Inf,
                                       tol = 1e-7, qfun = NULL) {
  for (p in params) {
    br <- .vd_breaks(qfun, p)
    for (x in xs) {
      num <- .vd_integrate(function(t) .vd_call(dfun, t, p), lower, x,
                           br)$value
      ana <- .vd_call(pfun, x, p)
      testthat::expect_true(
        abs(num - ana) < tol,
        info = sprintf("P(X<=%g): integral %.12g vs cdf %.12g at %s",
                       x, num, ana, .vd_label(p))
      )
    }
  }
  invisible(TRUE)
}

#' CDF is non-decreasing on a grid.
verify_cdf_monotone <- function(pfun, params, xs) {
  xs <- sort(xs)
  for (p in params) {
    v <- .vd_call(pfun, xs, p)
    testthat::expect_true(all(diff(v) >= -1e-15),
                          info = paste("cdf not monotone at", .vd_label(p)))
    testthat::expect_true(all(v >= 0 & v <= 1),
                          info = paste("cdf outside [0,1] at", .vd_label(p)))
  }
  invisible(TRUE)
}

#' Quantile function inverts the CDF: p(q(u)) == u.
verify_quantile_inverts <- function(pfun, qfun, params,
                                    probs = c(1e-10, 1e-6, 1e-3, 0.01, 0.1,
                                              0.25, 0.5, 0.75, 0.9, 0.99,
                                              0.999, 1 - 1e-6),
                                    tol = 1e-8) {
  for (p in params) {
    q <- .vd_call(qfun, probs, p)
    back <- .vd_call(pfun, q, p)
    rel <- abs(back - probs) / pmax(probs, 1e-300)
    testthat::expect_true(
      all(rel < tol | abs(back - probs) < 1e-14),
      info = sprintf("max rel err %.3g at %s", max(rel), .vd_label(p))
    )
  }
  invisible(TRUE)
}

#' log = TRUE / lower.tail = FALSE / log.p = TRUE agree with the plain forms
#' wherever the plain form is accurate.
verify_log_and_tail_args <- function(dfun, pfun, params, xs, tol = 1e-10) {
  for (p in params) {
    d <- .vd_call(dfun, xs, p)
    ld <- .vd_call(dfun, xs, p, log = TRUE)
    ok <- d > 1e-300
    testthat::expect_equal(ld[ok], log(d[ok]), tolerance = tol,
                           info = paste("log density at", .vd_label(p)))
    pl <- .vd_call(pfun, xs, p)
    pu <- .vd_call(pfun, xs, p, lower.tail = FALSE)
    testthat::expect_equal(pl + pu, rep(1, length(xs)), tolerance = tol,
                           info = paste("lower + upper tail at", .vd_label(p)))
    lp <- .vd_call(pfun, xs, p, log.p = TRUE)
    ok <- pl > 1e-300
    testthat::expect_equal(lp[ok], log(pl[ok]), tolerance = tol,
                           info = paste("log.p at", .vd_label(p)))
  }
  invisible(TRUE)
}

#' Density is exactly 0 (log density -Inf) outside the support.
verify_outside_support <- function(dfun, params, outside) {
  for (p in params) {
    testthat::expect_true(all(.vd_call(dfun, outside, p) == 0),
                          info = paste("density not 0 outside support at",
                                       .vd_label(p)))
    testthat::expect_true(all(.vd_call(dfun, outside, p, log = TRUE) == -Inf),
                          info = paste("log density not -Inf outside support at",
                                       .vd_label(p)))
  }
  invisible(TRUE)
}

#' Random generator matches the CDF (Kolmogorov-Smirnov, continuous only).
#' alpha is small on purpose: the seed is fixed, so this is a gross-error
#' detector, not a hypothesis test.
verify_rng_ks <- function(rfun, pfun, params, n = 10000L, alpha = 1e-4,
                          seed = 20261023L) {
  for (p in params) {
    withr::with_seed(seed, x <- do.call(rfun, c(list(n), p)))
    ks <- suppressWarnings(stats::ks.test(x, function(q) .vd_call(pfun, q, p)))
    testthat::expect_true(
      ks$p.value > alpha / length(params),
      info = sprintf("KS p = %.3g at %s", ks$p.value, .vd_label(p))
    )
  }
  invisible(TRUE)
}

#' Sample mean and variance agree with analytic moments within k * MCSE.
#' mean_fun / var_fun take the parameter list and return the analytic value.
verify_rng_moments <- function(rfun, params, mean_fun, var_fun, n = 100000L,
                               k = 4, seed = 20261023L) {
  for (p in params) {
    withr::with_seed(seed, x <- do.call(rfun, c(list(n), p)))
    mu <- mean_fun(p)
    v <- var_fun(p)
    mcse_mean <- sqrt(v / n)
    # MCSE of the sample variance uses the 4th central moment estimate.
    m4 <- mean((x - mean(x))^4)
    mcse_var <- sqrt(max(m4 - stats::var(x)^2, 0) / n)
    testthat::expect_true(abs(mean(x) - mu) < k * mcse_mean,
                          info = sprintf("mean %.6g vs %.6g at %s", mean(x), mu,
                                         .vd_label(p)))
    testthat::expect_true(abs(stats::var(x) - v) < k * mcse_var + 1e-12,
                          info = sprintf("var %.6g vs %.6g at %s",
                                         stats::var(x), v, .vd_label(p)))
  }
  invisible(TRUE)
}

#' Analytic gradient equals a numerical gradient.
#' fun(theta) returns a scalar; grad_fun(theta) returns the analytic gradient.
verify_gradient <- function(fun, grad_fun, theta, tol = 1e-6) {
  num <- if (requireNamespace("numDeriv", quietly = TRUE)) {
    numDeriv::grad(fun, theta)
  } else {
    h <- 1e-5 * pmax(abs(theta), 1)
    vapply(seq_along(theta), function(i) {
      e <- replace(numeric(length(theta)), i, h[i])
      (fun(theta + e) - fun(theta - e)) / (2 * h[i])
    }, numeric(1))
  }
  ana <- grad_fun(theta)
  rel <- abs(num - ana) / pmax(abs(num), 1)
  testthat::expect_true(all(rel < tol),
                        info = sprintf("max rel gradient err %.3g", max(rel)))
  invisible(TRUE)
}

#' Compare against a high-precision or independent reference implementation.
verify_against_reference <- function(fun, ref_fun, params, xs, tol = 1e-12) {
  for (p in params) {
    a <- .vd_call(fun, xs, p)
    b <- .vd_call(ref_fun, xs, p)
    rel <- abs(a - b) / pmax(abs(b), .Machine$double.xmin)
    testthat::expect_true(all(rel < tol | a == b),
                          info = sprintf("max rel err %.3g at %s", max(rel),
                                         .vd_label(p)))
  }
  invisible(TRUE)
}
