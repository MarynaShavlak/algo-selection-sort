"""Приклад 4 — GIF/MP4-анімації для README.

Показує АЛГОРИТМ У РУСІ там, де статичний кадр поступається: курсор ``j`` біжить
суфіксом, «біжучий мінімум» (бурштиновий) перестрибує на кожного нового, ще
меншого кандидата, і лише наприкінці проходу — **один обмін** ↔, після якого
зелений префікс росте зліва. Статичні рисунки (``.png``) генерують приклади
00–03; тут — лише анімації (по одному кадру на кожну подію журналу).

1. ``sort_intro`` — основний масив сортується крок за кроком;
2. ``sort_reversed`` — гірший випадок: помітно більше обмінів;
3. ``sort_sorted`` — НЕадаптивність: курсор однаково сканує весь суфікс, але
   жодного справжнього обміну (кожен ``min_idx == i``).

Запуск:  ``python examples/04_animations.py``      (uk → docs/images/)
         ``python examples/04_animations.py en``   (en → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_anim
from _arrays import INTRO, REVERSED, SORTED

from selection_sort.core import selection_sort_steps  # noqa: E402
from selection_sort.i18n import t  # noqa: E402
from selection_sort.visualization import configure_style, draw_selection_step  # noqa: E402

# Тривалість кадру за типом події (мс): початок проходу, новий мінімум та обмін
# тримаємо довше — це опорні моменти.
_DUR = {"init": 1300, "pass_start": 1100, "compare_newmin": 1000,
        "compare_keep": 650, "swap": 1500, "self_swap": 1100, "final": 2600}


def _duration(event) -> int:
    kind = event["kind"]
    if kind == "compare":
        return _DUR["compare_newmin"] if event["new_min"] else _DUR["compare_keep"]
    if kind == "swap":
        return _DUR["self_swap"] if event["self_swap"] else _DUR["swap"]
    return _DUR.get(kind, 800)


def animate_sort(example, name: str) -> None:
    """GIF/MP4: кадр головного кроку на кожну подію журналу."""
    key, label = example.key, example.label
    _, events = selection_sort_steps(example.data, key=key)
    max_value = max(float((key or (lambda x: x))(x)) for x in example.data)
    figures = [draw_selection_step(e, key=key, label=label, max_value=max_value)
               for e in events]
    durations = [_duration(e) for e in events]
    save_anim(figures, name, durations)
    print(t("  {name}: {n} кадрів").format(name=name, n=len(figures)))


def main() -> None:
    configure_style()
    print(t("Генерую GIF/MP4-анімації…"))

    # імена — БЕЗ розширення: save_anim сам додасть .gif (+ .mp4 за наявності ffmpeg)
    animate_sort(INTRO, "sort_intro")            # основний масив
    animate_sort(REVERSED, "sort_reversed")      # гірший випадок
    animate_sort(SORTED, "sort_sorted")          # НЕадаптивність

    print_saved_location()


if __name__ == "__main__":
    main()
