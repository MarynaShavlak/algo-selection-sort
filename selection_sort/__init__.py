"""Навчальна реалізація та візуалізація сортування прямим вибором (Selection Sort).

Пакет розділено на модулі:

* :mod:`selection_sort.core` — сам алгоритм (``selection_sort``,
  ``selection_sort_stable``, ``selection_sort_steps``), лічильники операцій та
  утиліти;
* :mod:`selection_sort.visualization` — функції малювання масиву стовпчиків,
  кроків, еволюції, підсумку та графіка складності (потребують ``matplotlib``);
* :mod:`selection_sort.walkthrough` — покрокова візуалізація «код ↔ масив» із
  підсвічуванням активних рядків коду (потребує ``matplotlib``);
* :mod:`selection_sort.animation` — збірка анімацій GIF (Pillow) + MP4 (ffmpeg).

``core`` та ``i18n`` не тягнуть ``matplotlib``, тож ``import selection_sort``
лишається легким; модулі малювання імпортують явно
(``from selection_sort.visualization import …`` / ``… .walkthrough import …``).

Приклад::

    from selection_sort import selection_sort, selection_sort_stable

    print(selection_sort([5, 3, 8, 4, 2]))            # [2, 3, 4, 5, 8]
    print(selection_sort_stable([5, 3, 8, 4, 2]))     # [2, 3, 4, 5, 8] (стабільний варіант)
"""

from .core import (
    Event,
    count_operations,
    is_sorted,
    selection_sort,
    selection_sort_stable,
    selection_sort_steps,
)
from .i18n import get_lang, set_lang, t

__all__ = [
    "selection_sort",
    "selection_sort_stable",
    "selection_sort_steps",
    "count_operations",
    "is_sorted",
    "Event",
    # двомовні підписи (uk/en) — без важких залежностей, тож безпечно тут
    "t",
    "set_lang",
    "get_lang",
]

# Єдине джерело правди для версії пакета: pyproject.toml читає його звідси через
# [tool.setuptools.dynamic] version = { attr = "selection_sort.__version__" }.
__version__ = "1.0.0"
