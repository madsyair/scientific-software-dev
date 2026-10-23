# The R verification helpers pass correct code and catch broken code.
helpers <- file.path("..", "..", "scientific-software-dev", "assets", "verification")
source(file.path(helpers, "verify_distribution.R"))
source(file.path(helpers, "verify_estimator.R"))

grid <- list(list(mean = 0, sd = 1), list(mean = 3, sd = 0.01),
             list(mean = -50, sd = 20))
xs <- c(-3, -0.5, 0, 1.2, 4)

loglik <- function(th) sum(dnorm(c(0.3, 1.1), th[1], th[2], log = TRUE))
score <- function(th) {
  x <- c(0.3, 1.1)
  c(sum((x - th[1]) / th[2]^2), sum(-1 / th[2] + (x - th[1])^2 / th[2]^3))
}

# Run expectations inside a sandbox and report whether any failed.
fails <- function(code) {
  tryCatch({
    force(code)
    FALSE
  }, expectation_failure = function(e) TRUE)
}

test_that("correct normal passes every helper", {
  verify_density_integrates(dnorm, grid, qfun = qnorm)
  verify_cdf_matches_density(dnorm, pnorm, grid, c(-60, 2.99, 3, 3.02), qfun = qnorm)
  verify_cdf_monotone(pnorm, grid, seq(-100, 100, by = 0.5))
  verify_quantile_inverts(pnorm, qnorm, grid)
  verify_log_and_tail_args(dnorm, pnorm, grid, xs)
  verify_outside_support(dexp, list(list(rate = 2)), c(-1, -0.1))
  verify_rng_ks(rnorm, pnorm, grid)
  verify_rng_moments(rnorm, grid, function(p) p$mean, function(p) p$sd^2)
  verify_gradient(loglik, score, c(0.5, 1.3))
})

test_that("broken density and gradient are caught", {
  bad_d <- function(x, mean = 0, sd = 1, log = FALSE) 1.01 * dnorm(x, mean, sd)
  expect_true(fails(verify_density_integrates(bad_d, grid, qfun = qnorm)))
  expect_true(fails(verify_gradient(loglik, function(th) 2 * score(th), c(0.5, 1.3))))
})

test_that("estimator simulation measures bias and coverage", {
  sim <- simulate_estimator(function(r) rnorm(30, 5, 2),
                            function(d) list(est = mean(d), se = sd(d) / sqrt(length(d))),
                            truth = 5, R = 2000)
  expect_estimator_ok(sim, check_coverage = FALSE)
  expect_gt(sim$coverage, 0.92)
  biased <- simulate_estimator(function(r) rnorm(30, 5, 2),
                               function(d) list(est = mean(d) + 0.2), truth = 5, R = 2000)
  expect_true(fails(expect_estimator_ok(biased)))
  expect_identical(replications_for_coverage(), 1900)
})
