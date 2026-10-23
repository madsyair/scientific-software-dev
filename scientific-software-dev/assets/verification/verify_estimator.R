# Simulation-study helpers for estimators (skill: scientific-software-dev).
# Performance measures and Monte Carlo standard errors follow
# Morris, White & Crowther (2019), Statistics in Medicine 38(11), 2074-2102.
#
# Requires testthat and withr (add both to Suggests in DESCRIPTION).
# Copy to tests/testthat/helper-verify_estimator.R. Keep heavy simulations in
# harness/02-math/scripts/ and use a small R inside unit tests together with
# skip_on_cran().

#' Run a simulation study for one estimator.
#'
#' @param gen_data function(rep) returning one simulated data set.
#' @param estimator function(data) returning list(est = , se = ) (se optional).
#' @param truth true value of the estimand.
#' @param R number of replications.
#' @param seed RNG seed (the whole study is reproducible).
#' @param level nominal confidence level for Wald intervals est +/- z * se.
#' @return one-row data.frame of performance measures with MCSEs.
simulate_estimator <- function(gen_data, estimator, truth, R = 1000L,
                               seed = 20261023L, level = 0.95) {
  z <- stats::qnorm(1 - (1 - level) / 2)
  out <- withr::with_seed(seed, {
    t(vapply(seq_len(R), function(r) {
      fit <- estimator(gen_data(r))
      c(est = fit$est, se = if (is.null(fit$se)) NA_real_ else fit$se)
    }, numeric(2)))
  })
  est <- out[, "est"]
  se <- out[, "se"]
  ok <- is.finite(est)
  est <- est[ok]
  se <- se[ok]
  n <- length(est)
  emp_se <- stats::sd(est)
  res <- data.frame(
    n_ok = n,
    bias = mean(est) - truth,
    mcse_bias = emp_se / sqrt(n),
    emp_se = emp_se,
    mcse_emp_se = emp_se / sqrt(2 * (n - 1)),
    rmse = sqrt(mean((est - truth)^2))
  )
  if (all(is.finite(se))) {
    cover <- mean(est - z * se <= truth & truth <= est + z * se)
    model_se <- sqrt(mean(se^2))
    res$coverage <- cover
    res$mcse_coverage <- sqrt(cover * (1 - cover) / n)
    res$model_se <- model_se
    res$rel_err_model_se <- model_se / emp_se - 1
  }
  res
}

#' Assert a simulation result is consistent with an unbiased estimator and,
#' when SEs are available, nominal coverage. k sets the false-alarm rate
#' (k = 4 gives about 6e-5 per check under normality).
expect_estimator_ok <- function(sim, level = 0.95, k = 4,
                                check_bias = TRUE, check_coverage = TRUE) {
  if (check_bias) {
    testthat::expect_true(
      abs(sim$bias) < k * sim$mcse_bias,
      info = sprintf("bias %.4g, MCSE %.4g", sim$bias, sim$mcse_bias)
    )
  }
  if (check_coverage && !is.null(sim$coverage)) {
    mcse <- sqrt(level * (1 - level) / sim$n_ok)
    testthat::expect_true(
      abs(sim$coverage - level) < k * mcse,
      info = sprintf("coverage %.4f vs %.2f (MCSE %.4f)", sim$coverage, level,
                     mcse)
    )
  }
  invisible(sim)
}

#' Smallest R giving a target MCSE for coverage (planning helper).
replications_for_coverage <- function(target_mcse = 0.005, level = 0.95) {
  ceiling(level * (1 - level) / target_mcse^2 - 1e-9)
}
