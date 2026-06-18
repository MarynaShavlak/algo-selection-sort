# Quick start

[🇺🇦 Українська](USAGE.md)  ·  **🇬🇧 English**

> Part of the documentation of [“Selection Sort: a step-by-step walkthrough”](README.en.md). This page covers installation and running the examples and tests. For the repository layout see [PROJECT_STRUCTURE.en.md](PROJECT_STRUCTURE.en.md).

> **Python ≥ 3.8 required.** The code uses `from __future__ import annotations`, so it runs on 3.8+ (developed and tested on 3.12).

```bash
# 1. Dependencies
pip install -r requirements.txt
# or install the package in development mode:
pip install -e .
# (optional) MP4 video for the animations without root — adds ffmpeg from imageio-ffmpeg:
pip install -e ".[video]"

# 2. Reproduce all figures and console output (in Ukrainian → docs/images/)
python examples/00_intuition.py          # intuition: the array + one pass (scan → minimum → swap)
python examples/01_intro.py              # the main array [5, 3, 8, 4, 2, 7] (step-by-step)
python examples/02_cases.py              # non-adaptivity: best/worst cases + complexity plot
python examples/03_stability.py          # (in)stability: standard version ↔ stable variant
python examples/04_animations.py         # GIF+MP4 animations: sorting in motion
python examples/05_code_walkthrough.py   # code ↔ array panels
python examples/06_full_walkthrough.py   # full INTRO trace (29 frames) + auto README block

# 3. The same in English (→ docs/images/en/) — add the `en` argument:
python examples/01_intro.py en
python examples/04_animations.py en
```

Together the seven scripts generate **47 static figures** (`.png`), **4 GIF animations** (`.gif`) and **4 MP4 videos** (`.mp4`) in [`docs/images/`](docs/images) and print console output; with the `en` argument the same media in English go to [`docs/images/en/`](docs/images/en). The `06_full_walkthrough.py` example additionally refreshes the full-trace block in the README between the `<!-- WALKTHROUGH:START/END -->` markers (idempotently). They run in a few seconds (the animations — up to half a minute). **MP4** is encoded only if `ffmpeg` is available (system-wide or from `imageio-ffmpeg`); without it only the GIFs are built — the build never fails.

Check the algorithm's correctness (results cross-checked against the built-in `sorted()`):

```bash
python tests/test_core.py     # core correctness (no external dependencies)
python tests/test_smoke.py    # smoke: rendering, GIF and i18n do not fail (matplotlib, pillow)
# or both via pytest (pip install -e ".[dev]"):
pytest
```

`test_core.py` covers the match of the standard, stable and instrumented versions with the built-in `sorted()` (all learning arrays + a random series), **non-adaptivity** (always $\frac{n(n-1)}{2}$ comparisons — the same for any input), the **minimum number of swaps** ($\le n-1$), **(in)stability** (the standard version may reorder equal keys, the stable variant does not), the internal consistency of the instrumented version's event journal and edge cases (empty array, single element, all equal). The smoke tests in `test_smoke.py` check that every drawing function and the GIF assembly run without errors, and that **all Cyrillic labels have an English translation** (the `missing_translations` audit).

Minimal library usage:

```python
from selection_sort import selection_sort, selection_sort_stable, count_operations

print(selection_sort([5, 3, 8, 4, 2]))            # [2, 3, 4, 5, 8]
print(selection_sort_stable([5, 3, 8, 4, 2]))     # [2, 3, 4, 5, 8] (stable variant)
print(count_operations([6, 5, 4, 3, 2, 1]))       # {'comparisons': 15, 'swaps': 3, 'passes': 6}
```
