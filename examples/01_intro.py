"""Приклад 1 — основний масив ``[5, 3, 8, 4, 2, 7]``.

Відтворює весь покроковий розбір із README: сам масив, кадри одного повного
проходу (скидання ``min_idx`` → сканування суфікса → єдиний обмін), зведену
сітку еволюції по проходах і підсумковий рисунок. Друкує повне трасування (саме
воно дослівно наведене в README). Усі рисунки зберігаються в ``docs/images/``.

Запуск:  ``python examples/01_intro.py``      (українською → docs/images/)
         ``python examples/01_intro.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _arrays import INTRO

from selection_sort.core import (  # noqa: E402
    selection_sort,
    selection_sort_stable,
    selection_sort_steps,
)
from selection_sort.i18n import t  # noqa: E402
from selection_sort.visualization import (  # noqa: E402
    array_str,
    configure_style,
    draw_evolution,
    draw_result,
    draw_selection_step,
    print_result,
    step_caption,
)

EXAMPLE = INTRO
#: Прохід, кадри якого виносимо в README (i = 0: «біжучий мінімум» двічі стрибає).
FOCUS_PASS = 0


def print_trace(events) -> None:
    """Друкує покрокове трасування за проходами (саме воно — у README)."""
    print(t("Покроковий розбір масиву {arr}").format(arr=array_str(EXAMPLE.data)))
    print()
    n_passes = max(e["i"] for e in events if e["kind"] == "swap") + 1
    for i in range(n_passes):
        print(t("Прохід i = {i}").format(i=i))
        for e in events:
            if e["kind"] == "compare" and e["i"] == i:
                print(f"  j={e['j']}: {step_caption(e)}")
        sw = next(e for e in events if e["kind"] == "swap" and e["i"] == i)
        print(t("  → {verdict};  масив: {arr}").format(
            verdict=step_caption(sw), arr=array_str(sw["array"])))
        print()


def main() -> None:
    configure_style()
    arr = EXAMPLE.data
    max_value = max(arr)

    # 1) алгоритм із журналом подій (стандартна версія — як у конспекті)
    _, events = selection_sort_steps(arr)
    comparisons = events[-1]["comparisons"]
    swaps = events[-1]["swaps"]
    passes = sum(1 for e in events if e["kind"] == "swap")
    print(t("Журнал: {n} подій ({k} порівнянь, {sw} обмінів, {p} проходів).").format(
        n=len(events), k=comparisons, sw=swaps, p=passes))
    print()

    # 2) повне трасування по проходах (саме воно дослівно наведене в README)
    print_trace(events)

    # 3) кадри одного повного проходу: скидання min → сканування → обмін
    focus = [e for e in events if e["i"] == FOCUS_PASS
             and e["kind"] in ("pass_start", "compare", "swap")]
    for k, e in enumerate(focus):
        save_figure(draw_selection_step(e, max_value=max_value), f"step_intro_{k}.png")

    # 4) зведена сітка еволюції по проходах
    save_figure(draw_evolution(events, t("Еволюція: масив після кожного проходу")),
                "evolution_intro.png")

    # 5) підсумковий рисунок: відсортований масив + статистика
    save_figure(draw_result(events), "result_intro.png")

    # 6) підсумок у консоль (вхід / вихід / лічильники)
    print_result(events)

    # 7) звірка: стандартна, стабільна та інструментована версії == sorted()
    expected = sorted(arr)
    assert selection_sort(list(arr)) == expected
    assert selection_sort_stable(list(arr)) == expected
    assert selection_sort_steps(arr)[0] == expected
    print()
    print(t("Звірка: стандартна, стабільна та інструментована версії дають той самий результат, що й sorted() ✓"))

    print_saved_location()


if __name__ == "__main__":
    main()
