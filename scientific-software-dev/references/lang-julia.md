# Rujukan Julia

## Kerangka paket
```julia
using PkgTemplates
t = Template(; user="<github-user>", plugins=[
    Git(), License(; name="MIT"), GitHubActions(), Codecov(),
    Documenter{GitHubActions}(), Formatter(; style="blue"),
])
t("NamaPaket")
```
Struktur:
```
src/NamaPaket.jl        # module, export, include
src/core/<topik>.jl     # inti numerik
src/<topik>.jl          # tipe + metode publik
test/runtests.jl        # @testset per berkas
test/verify_helpers.jl  # salinan assets/verification/verify_distribution.jl
docs/make.jl            # Documenter
Project.toml            # [compat] lengkap
CITATION.cff
```

## Konvensi
- Distribusi baru: subtipe `ContinuousUnivariateDistribution` dan implementasi `pdf`, `logpdf`, `cdf`, `quantile`, `rand(::AbstractRNG, d)`, `minimum`, `maximum`, `insupport`, `params`, `mean`, `var` sesuai antarmuka `Distributions.jl`.
- Model: implementasikan antarmuka `StatsAPI.jl` (`fit`, `coef`, `vcov`, `loglikelihood`, `nobs`, `predict`).
- Tipe parametrik `struct Foo{T<:Real}`; jaga stabilitas tipe (`@code_warntype`, JET).
- Validasi di konstruktor dengan `ArgumentError`/`DomainError`; sediakan `check_args=false` untuk jalur cepat internal.
- Acak: semua fungsi acak menerima `rng::AbstractRNG` sebagai argumen pertama.

## Uji
- `Test` (`@test`, `@test_throws`, `@testset`), `isapprox(a, b; rtol, atol)`.
- `QuadGK.jl` untuk integral, `FiniteDiff.jl`/`ForwardDiff.jl` untuk gradien, `BigFloat` untuk presisi tinggi, `HypothesisTests.jl` untuk KS/AD.
- Property-based: `Supposition.jl`.
- Kualitas paket: `Aqua.test_all(NamaPaket)`; analisis statis: `JET.test_package(NamaPaket)`.
- Contoh di docstring sebagai `jldoctest`.

## Gerbang (bawaan gates.json)
| Gerbang | Perintah |
|---|---|
| G5 uji | `julia --project -e 'using Pkg; Pkg.test(coverage=true)'` |
| G5 kualitas | Aqua + JET di dalam `runtests.jl` |
| G7 dokumen | `julia --project=docs docs/make.jl` |
| G8 rilis | `[compat]` lengkap, CI matriks LTS + rilis, TagBot |
