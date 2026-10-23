# Rujukan R

## Kerangka paket
```r
usethis::create_package("namapaket")
usethis::use_mit_license()          # atau use_gpl3_license()
usethis::use_testthat(3)            # edisi 3
usethis::use_roxygen_md()
usethis::use_readme_rmd(); usethis::use_news_md()
usethis::use_vignette("namapaket"); usethis::use_vignette("metodologi")
usethis::use_github_action("check-standard")
usethis::use_github_action("test-coverage")
usethis::use_lintr()
usethis::use_build_ignore("harness")
usethis::use_citation()
```

## Struktur yang disarankan
```
R/
  zzz-core-<topik>.R     # inti numerik (internal, tanpa validasi berat)
  <topik>.R              # API publik + roxygen
  utils-validate.R       # validasi masukan bersama
  methods-<kelas>.R      # print/summary/coef/predict
tests/testthat/
  helper-verify.R        # salinan assets/verification/verify_*.R
  test-<topik>.R
vignettes/
inst/CITATION
```

## Konvensi
- Distribusi: `d<nama>(x, ..., log = FALSE)`, `p<nama>(q, ..., lower.tail = TRUE, log.p = FALSE)`, `q<nama>(p, ..., lower.tail = TRUE, log.p = FALSE)`, `r<nama>(n, ...)`. Daur ulang vektor seperti `stats`, parameter tidak sah → `NaN` + peringatan.
- Model: kembalikan objek S3 dengan kelas, metode `print`, `summary`, `coef`, `vcov`, `logLik`, `predict`, `fitted`, `residuals`, `nobs` sesuai relevansi.
- Validasi: `checkmate` atau `rlang::abort()`/`cli::cli_abort()` dengan pesan jelas.
- Efek samping: `withr::local_*` / `on.exit()`.
- Kode terkompilasi: Rcpp/RcppArmadillo hanya bila profil (`profvis`, `bench::mark`) menunjukkan perlu; catat sebagai ADR.

## Uji
- `testthat` 3e: `expect_equal(x, y, tolerance = ...)`, `expect_identical`, `expect_error(..., class = )`, `expect_warning`, `expect_snapshot` untuk keluaran cetak.
- Uji berat: `skip_on_cran()`; uji yang butuh paket Suggests: `skip_if_not_installed()`.
- Seed: `withr::local_seed(123)` di dalam `test_that`.
- Presisi tinggi: `Rmpfr`. Gradien: `numDeriv::grad`, `numDeriv::hessian`. Integrasi: `stats::integrate`, `cubature`.
- Property-based: `quickcheck` atau `hedgehog`.
- Simbolik: `caracas` (SymPy) atau `Ryacas`.
- SBC: paket `SBC`.

## Gerbang (perintah bawaan di gates.json)
| Gerbang | Perintah |
|---|---|
| G5 uji | `devtools::test(stop_on_failure = TRUE)` |
| G5 lint | `lintr::lint_package()` (0 temuan) |
| G5 cakupan | `covr::package_coverage()` |
| G7 dokumen | `devtools::document()`; vignette dibangun di `R CMD check` |
| G8 cek | `devtools::check(args = "--as-cran", error_on = "note")`, `urlchecker::url_check()`, `spelling::spell_check_package()` |

## CRAN
- Contoh < 5 detik; `\donttest{}` untuk yang lebih lama.
- Tidak menulis ke direktori pengguna; pakai `tempdir()`.
- Maksimal 2 core dalam contoh/uji.
- `cran-comments.md` menjelaskan note yang tersisa.
