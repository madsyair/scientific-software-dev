# Rujukan Python

## Kerangka paket (src-layout)
```
namapaket/
├── pyproject.toml
├── src/namapaket/
│   ├── __init__.py          # API publik (__all__)
│   ├── _core/<topik>.py     # inti numerik murni
│   ├── <topik>.py           # API publik + validasi
│   └── py.typed
├── tests/
│   ├── conftest.py          # fixture, seed, rng
│   ├── verify_helpers.py    # salinan assets/verification/verify_*.py
│   └── test_<topik>.py
├── docs/                    # mkdocs-material + mkdocstrings, atau sphinx + numpydoc
├── CITATION.cff
└── CHANGELOG.md
```
Alat bawaan: `uv` (lingkungan & build), `hatchling` (backend build), `ruff` (lint + format), `mypy` atau `pyright` (tipe), `pytest`, `pytest-cov`, `hypothesis`.

Contoh `pyproject.toml` minimum:
```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "namapaket"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["numpy>=1.24", "scipy>=1.10"]

[project.optional-dependencies]
dev = ["pytest", "pytest-cov", "hypothesis", "ruff", "mypy", "sympy", "mpmath"]

[tool.ruff.lint]
select = ["E", "F", "W", "I", "N", "UP", "B", "NPY", "D"]
[tool.ruff.lint.pydocstyle]
convention = "numpy"

[tool.mypy]
strict = true

[tool.pytest.ini_options]
addopts = "--doctest-modules"
testpaths = ["tests", "src"]
```

## Konvensi
- *Type hints* di semua API publik; `numpy.typing.ArrayLike`/`NDArray[np.float64]`.
- Acak: terima `rng: np.random.Generator | int | None` dan normalisasi dengan `np.random.default_rng(rng)`; jangan memakai state global `np.random.seed`.
- Vektorisasi dengan NumPy; *broadcasting* mengikuti aturan NumPy.
- Ikuti API `scipy.stats` (`pdf/logpdf/cdf/sf/ppf/isf/rvs`) atau scikit-learn (`fit/predict`, atribut hasil berakhiran `_`).
- Galat: `ValueError` untuk nilai tidak sah, `TypeError` untuk tipe salah, pesan menyebut nama argumen.

## Uji
- `numpy.testing.assert_allclose(actual, desired, rtol=..., atol=...)`.
- Property-based: `hypothesis` + `hypothesis.extra.numpy`.
- Presisi tinggi: `mpmath`. Simbolik: `sympy`. Integrasi: `scipy.integrate.quad`.
- Uji lambat: tandai `@pytest.mark.slow`, jalankan terpisah.
- Mutasi: `mutmut run --paths-to-mutate src/namapaket/_core`.

## Gerbang (bawaan gates.json)
| Gerbang | Perintah |
|---|---|
| G5 uji + cakupan | `pytest --cov=src --cov-fail-under=80` |
| G5 lint | `ruff check .` dan `ruff format --check .` |
| G5 tipe | `mypy src` |
| G7 dokumen | `pytest --doctest-modules src` (dan `mkdocs build --strict` bila ada) |
| G8 rilis | `python -m build` lalu `twine check dist/*` |
