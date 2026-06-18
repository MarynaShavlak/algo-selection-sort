"""Приклад 0 — інтуїція сортування прямим вибором.

Ілюстрації для розділу «Інтуїція» README: що взагалі робить метод (за прохід
скануємо весь несортований суфікс, знаходимо найменший елемент і одним обміном
ставимо його на межу відсортованого префікса). Усі рисунки зберігаються в
``docs/images/``.

Запуск:  ``python examples/00_intuition.py``      (українською → docs/images/)
         ``python examples/00_intuition.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _arrays import INTRO

from selection_sort.i18n import t  # noqa: E402
from selection_sort.visualization import (  # noqa: E402
    configure_style,
    draw_array,
    draw_selection_idea,
)


def main() -> None:
    configure_style()
    arr = INTRO.data

    # 1) нейтральний масив — стовпчики як значення елементів
    save_figure(draw_array(arr), "array_intro.png")

    # 2) один прохід: скануємо суфікс → знаходимо мінімум → ставимо на місце
    save_figure(draw_selection_idea(arr), "selection_idea.png")

    print(t("Збережено рисунки інтуїції: масив і один прохід (сканування → мінімум → обмін)."))
    print_saved_location()


if __name__ == "__main__":
    main()
