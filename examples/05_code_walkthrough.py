"""Приклад 5 — покрокова візуалізація «код ↔ масив».

Кожен крок = рядок із двох панелей: ліворуч код алгоритму з **підсвіченими
активними рядками** (колір показує, яка гілка спрацювала), праворуч — **масив
стовпчиків** саме на цьому кроці. Логіку див. у ``selection_sort/walkthrough.py``.

Будуємо це для масиву з конспекту ``[5, 3, 8, 4, 2]`` (його трасування
збігається з розбором у конспекті) і генеруємо два артефакти:

* **статичну сітку** (``code_steps_conspect.png``) — лише «розв'язки» (старт +
  кожна гілка новий-мінімум/лишаємо + обмін кожного проходу + підсумок);
* **повну анімацію** (``code_walk_conspect.gif`` + ``.mp4``) — з проміжними
  кадрами «перевіряємо a[j] < a[min_idx]?» та скиданням ``min_idx`` на початку
  кожного проходу.

Запуск:  ``python examples/05_code_walkthrough.py``      (uk → docs/images/)
         ``python examples/05_code_walkthrough.py en``   (en → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_anim, save_figure
from _arrays import CONSPECT

import matplotlib.pyplot as plt  # noqa: E402

from selection_sort.i18n import t  # noqa: E402
from selection_sort.visualization import configure_style  # noqa: E402
from selection_sort.walkthrough import (  # noqa: E402
    build_steps,
    draw_code_walkthrough_grid,
    pick_illustrative,
    render_code_step,
)

EXAMPLE = CONSPECT

# Тривалість кадру анімації за типом кроку (мс): «розв'язки» тримаємо довше,
# проміжні кадри «перевірка» — коротше (вони лише створюють інтригу).
_DUR = {"init": 1500, "pass_start": 1100, "test": 850, "new_min": 1400,
        "keep": 1000, "swap": 1500, "self_swap": 1200, "final": 2800}


def main() -> None:
    configure_style()
    print(t("Генерую покрокові панелі «код ↔ масив»…"))

    arr = EXAMPLE.data
    max_value = max(arr)
    steps = build_steps(arr)

    # 1) статична сітка: старт + кожна гілка + обмін кожного проходу + підсумок
    shown = pick_illustrative(steps)
    grid = draw_code_walkthrough_grid(
        shown, t("Код ↔ масив: один рядок на кожен крок"), max_value=max_value)
    save_figure(grid, "code_steps_conspect.png")
    plt.close(grid)
    print(t("  {name}: сітка, {n} рядків").format(name="code_steps_conspect", n=len(shown)))

    # 2) повна анімація (із кадрами «перевіряємо a[j] < a[min_idx]?»)
    figures = [render_code_step(s, max_value=max_value) for s in steps]
    durations = [_DUR.get(s["kind"], 800) for s in steps]
    save_anim(figures, "code_walk_conspect", durations)
    print(t("  {name}: анімація, {n} кадрів").format(name="code_walk_conspect", n=len(figures)))

    print_saved_location()


if __name__ == "__main__":
    main()
