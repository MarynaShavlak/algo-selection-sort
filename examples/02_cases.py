"""Приклад 2 — НЕадаптивність: найкращий і гірший випадки.

Головна особливість прямого вибору серед простих сортувань: він **не
адаптивний**. Кількість порівнянь — завжди рівно :math:`n(n-1)/2`, незалежно від
входу. Тут це показано числами поряд:

* **Найкращий випадок** — уже відсортований масив: усе одно :math:`n(n-1)/2`
  порівнянь, але **0** справжніх обмінів (кожен ``min_idx == i``).
* **Гірший випадок** — зворотно відсортований масив: **та сама** кількість
  порівнянь, помітно більше обмінів — але все одно :math:`\\le n-1`.

На відміну від сортування вставками (найкращий випадок :math:`O(n)`) чи
бульбашки з ранньою зупинкою, прямий вибір на впорядкованому вході НЕ стає
швидшим. Друкує лічильники (саме вони — у README) і малює еволюцію по проходах
для обох випадків та графік складності. Усі рисунки зберігаються в
``docs/images/``.

Запуск:  ``python examples/02_cases.py``      (українською → docs/images/)
         ``python examples/02_cases.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _arrays import REVERSED, SORTED

from selection_sort.core import count_operations, selection_sort_steps  # noqa: E402
from selection_sort.i18n import t  # noqa: E402
from selection_sort.visualization import (  # noqa: E402
    array_str,
    configure_style,
    draw_evolution,
    draw_growth,
)


def main() -> None:
    configure_style()

    n = SORTED.n

    # --- найкращий випадок: уже відсортований масив (НЕадаптивність) ---------
    best = count_operations(SORTED.data)
    print(t("Найкращий випадок (НЕадаптивність) — вже відсортований масив {arr}").format(
        arr=array_str(SORTED.data)))
    print(t("  порівнянь: {c}   обмінів: {s}").format(
        c=best["comparisons"], s=best["swaps"]))

    # еволюція на відсортованому вході: 0 обмінів, але всі порівняння зроблено
    _, sorted_events = selection_sort_steps(SORTED.data)
    save_figure(draw_evolution(sorted_events,
                               t("Найкращий випадок (НЕадаптивність) — вже відсортований масив {arr}").format(
                                   arr=array_str(SORTED.data))),
                "evolution_sorted.png")

    # --- гірший випадок: зворотно відсортований масив -----------------------
    worst = count_operations(REVERSED.data)
    print(t("Гірший випадок — зворотно відсортований масив {arr}").format(
        arr=array_str(REVERSED.data)))
    print(t("  порівнянь: {c}   обмінів: {s}").format(
        c=worst["comparisons"], s=worst["swaps"]))
    print()

    # ключовий контраст: порівнянь однаково, обміни різняться
    print(t("Порівнянь однаково: {c} = n(n−1)/2 в обох випадках — прямий вибір НЕ адаптивний.").format(
        c=best["comparisons"]))
    print(t("Обміни різняться: {a} (відсортований) проти {b} (зворотний) — але обидва ≤ n−1 = {m}.").format(
        a=best["swaps"], b=worst["swaps"], m=n - 1))
    print()

    # еволюція на зворотному вході
    _, rev_events = selection_sort_steps(REVERSED.data)
    save_figure(draw_evolution(rev_events,
                               t("Гірший випадок — зворотно відсортований масив {arr}").format(
                                   arr=array_str(REVERSED.data))),
                "evolution_reversed.png")

    # --- графік складності: n² порівнянь проти n обмінів ---------------------
    save_figure(draw_growth(n_max=32), "growth.png")

    print_saved_location()


if __name__ == "__main__":
    main()
