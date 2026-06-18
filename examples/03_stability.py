"""Приклад 3 — (не)стабільність на масиві з дублікатами.

Стандартний прямий вибір **нестабільний**: єдиний обмін ``arr[i] ↔ arr[min_idx]``
наприкінці проходу може «перестрибнути» рівні ключі й змінити їхній взаємний
порядок. Це протилежно до бульбашки та вставок (вони стабільні). Стабільність
повертає **варіант зі зсувом** (:func:`selection_sort_stable`): замість обміну
мінімум виймається, блок зсувається праворуч, і мінімум вставляється на місце —
ціною :math:`O(n^2)` записів.

Щоб це побачити, беремо «мічені» дублікати — кожна копія рівного значення має
підрядковий номер (``5₁``, ``5₂``), що показує її початкове місце. Стандартна
версія ламає порядок рівних ключів, стабільна — зберігає. Усі рисунки
зберігаються в ``docs/images/``.

Запуск:  ``python examples/03_stability.py``      (українською → docs/images/)
         ``python examples/03_stability.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _arrays import DUPLICATES

import matplotlib.pyplot as plt  # noqa: E402

from selection_sort.core import selection_sort_stable, selection_sort_steps  # noqa: E402
from selection_sort.i18n import t  # noqa: E402
from selection_sort.visualization import (  # noqa: E402
    array_str,
    configure_style,
    draw_array,
    draw_array_state,
    draw_evolution,
)

EXAMPLE = DUPLICATES


def _is_stable(items) -> bool:
    """Серед рівних ключів номери копій ідуть зростанням → порядок збережено."""
    by_key: dict = {}
    for value, copy_no in items:
        prev = by_key.get(value)
        if prev is not None and copy_no < prev:
            return False
        by_key[value] = copy_no
    return True


def main() -> None:
    configure_style()
    key, label = EXAMPLE.key, EXAMPLE.label
    data = EXAMPLE.data

    # стандартна версія — порівняння за КЛЮЧЕМ (інакше дублікати-кортежі
    # сортувалися б за повним кортежем і виглядали б «стабільними»)
    standard, events = selection_sort_steps(data, key=key)
    stable = selection_sort_stable(list(data), key=key)

    assert not _is_stable(standard), "очікували НЕстабільний результат стандартної версії!"
    assert _is_stable(stable), "стабільний варіант виявився нестабільним!"

    print(t("Стабільність на масиві з дублікатами"))
    print(t("Вхід (підписи показують початковий порядок рівних ключів):"),
          array_str(data, label=label, key=key))
    print(t("Стандартний вибір:   {arr}  → нестабільно ✗ (рівні ключі переставлено)").format(
        arr=array_str(standard, label=label, key=key)))
    print(t("Стабільний варіант:  {arr}  → стабільно ✓ (порядок рівних збережено)").format(
        arr=array_str(stable, label=label, key=key)))
    print(t("Висновок: стандартний прямий вибір НЕстабільний; стабільність відновлює варіант зі зсувом."))
    print()

    # 1) нейтральний масив із міченими дублікатами
    save_figure(draw_array(data, key=key, label=label,
                           title=t("Стабільність на масиві з дублікатами")),
                "array_duplicates.png")

    # 2) еволюція стандартної версії по проходах (видно, як обмін ламає порядок)
    save_figure(draw_evolution(events,
                               t("Еволюція: масив після кожного проходу"),
                               key=key, label=label),
                "evolution_duplicates.png")

    # 3) два результати поряд: стандартний (нестабільний) ↔ стабільний варіант
    vmax = max(key(x) for x in data)
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(11, 4.3))
    draw_array_state(ax0, standard, key=key, label=label, max_value=vmax,
                     green_to=len(standard))
    ax0.set_title(t("Стандартний вибір (нестабільний)"), fontsize=12)
    draw_array_state(ax1, stable, key=key, label=label, max_value=vmax,
                     green_to=len(stable))
    ax1.set_title(t("Стабільний варіант (зсув замість обміну)"), fontsize=12)
    fig.suptitle(t("Стандартна версія руйнує порядок рівних ключів, стабільна — зберігає"),
                 fontsize=13.5)
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    save_figure(fig, "stability_compare.png")
    plt.close(fig)

    print_saved_location()


if __name__ == "__main__":
    main()
