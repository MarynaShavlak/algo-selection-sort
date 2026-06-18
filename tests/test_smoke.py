"""Smoke-тести: візуалізація, збірка GIF та i18n виконуються без помилок.

На відміну від ``test_core.py`` (який перевіряє ЧИСЛА), ці тести не звіряють
«правильність картинки» — лише що кожна функція малювання повертає фігуру й не
кидає винятків, що ``save_gif`` збирає валідний GIF, що панелі «код ↔ масив»
будуються, а ВСІ кириличні підписи пакета мають англійський переклад
(аудит ``missing_translations``).

Потребують ``matplotlib`` і ``pillow``.

Запуск::

    pytest
    python tests/test_smoke.py    # вбудований раннер, без pytest
"""

from __future__ import annotations

import os
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")  # без графічного дисплея — ДО імпорту pyplot

import matplotlib.pyplot as plt  # noqa: E402

# корінь репозиторію та examples/ у sys.path
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (_ROOT, os.path.join(_ROOT, "examples")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from selection_sort.animation import save_animation, save_gif  # noqa: E402
from selection_sort.core import selection_sort_steps  # noqa: E402
from selection_sort.i18n import missing_translations, set_lang  # noqa: E402
from selection_sort.visualization import (  # noqa: E402
    array_str,
    configure_style,
    draw_array,
    draw_evolution,
    draw_growth,
    draw_result,
    draw_selection_idea,
    draw_selection_step,
    print_result,
    step_caption,
    step_summary,
    step_title,
)
from selection_sort.walkthrough import (  # noqa: E402
    build_steps,
    code_legend_handles,
    draw_code_walkthrough_grid,
    pick_illustrative,
    render_code_step,
)

_ARR = [5, 3, 8, 4, 2, 7]
_SORTED = [1, 2, 3, 4, 5, 6]
# мічені дублікати (значення, № копії) — як у examples/_arrays.DUPLICATES
_DUP = [(5, 1), (2, 1), (5, 2), (2, 2), (1, 1)]
_DUP_KEY = lambda it: it[0]            # noqa: E731
_DUP_LABEL = lambda it: f"{it[0]}_{it[1]}"  # noqa: E731


def test_draw_functions_return_figures():
    """Кожна функція малювання відпрацьовує без винятків і дає фігуру."""
    configure_style()
    _, events = selection_sort_steps(_ARR)
    kinds = {e["kind"] for e in events}
    assert {"init", "pass_start", "compare", "swap", "final"} <= kinds

    figures = [
        draw_array(_ARR),
        draw_array(_DUP, key=_DUP_KEY, label=_DUP_LABEL, title="t"),
        draw_evolution(events, "t"),
        draw_result(events),
        draw_selection_idea(_ARR),
        draw_growth(n_max=20),
    ]
    # головний кадр кроку — для всіх типів подій
    figures.extend(draw_selection_step(e, max_value=8) for e in events)
    for fig in figures:
        assert fig is not None
        plt.close(fig)


def test_evolution_with_self_swaps():
    """Еволюція на відсортованому вході (усі проходи — самообміни) рендериться."""
    _, events = selection_sort_steps(_SORTED)
    assert all(e["self_swap"] for e in events if e["kind"] == "swap")
    fig = draw_evolution(events, "t")
    assert fig is not None
    plt.close(fig)


def test_step_texts():
    """Текстові заголовки/підписи містять ключові пояснення для кожного типу події."""
    _, events = selection_sort_steps(_ARR)
    init_txt = step_summary(events[0])
    assert "Старт" in init_txt
    newmin = next(e for e in events if e["kind"] == "compare" and e["new_min"])
    keep = next(e for e in events if e["kind"] == "compare" and not e["new_min"])
    assert "новий мінімум" in step_caption(newmin)
    assert "не змінюється" in step_caption(keep)
    real = next(e for e in events if e["kind"] == "swap" and not e["self_swap"])
    self_ = next(e for e in events if e["kind"] == "swap" and e["self_swap"])
    assert "обмін" in step_caption(real)
    assert "без обміну" in step_caption(self_)
    for e in events:
        assert step_title(e)
    assert array_str(_ARR) == "[5, 3, 8, 4, 2, 7]"


def test_save_gif_creates_valid_gif():
    """save_gif збирає багатокадровий GIF із кількох фігур."""
    from PIL import Image

    frames = []
    for i in range(3):
        fig, ax = plt.subplots(figsize=(2, 2))
        ax.bar([0, 1, 2], [1, i + 1, 2])   # кадри РІЗНІ, інакше GIF злив би їх в один
        ax.set_title(str(i))
        frames.append(fig)

    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "smoke.gif")
        save_gif(frames, out, [200, 200, 200])
        assert os.path.exists(out)
        with Image.open(out) as im:
            assert im.n_frames == 3
            assert im.info.get("loop") == 0


def test_save_gif_rejects_empty():
    """Порожній список кадрів має давати зрозумілий ValueError, а не падати глибше."""
    with tempfile.TemporaryDirectory() as d:
        raised = False
        try:
            save_gif([], os.path.join(d, "x.gif"), 100)
        except ValueError:
            raised = True
        assert raised, "save_gif мав кинути ValueError на порожньому списку"


def test_save_animation_writes_gif_and_maybe_mp4():
    """save_animation: GIF збирається ЗАВЖДИ; MP4 — лише якщо доступний ffmpeg."""
    from PIL import Image

    frames = []
    for i in range(3):
        fig, ax = plt.subplots(figsize=(2.5, 2))   # непарні пікселі — перевірка парного паддингу MP4
        ax.bar([0, 1, 2], [1, i + 1, 2])
        ax.set_title(str(i))
        frames.append(fig)

    with tempfile.TemporaryDirectory() as d:
        gif = os.path.join(d, "anim.gif")
        mp4 = os.path.join(d, "anim.mp4")
        result = save_animation(frames, gif, [200, 200, 200], mp4_path=mp4)

        assert os.path.exists(gif)                  # GIF — гарантований формат
        with Image.open(gif) as im:
            assert im.n_frames == 3
        # MP4 — best-effort: якщо ffmpeg є, save_animation повертає шлях і файл існує;
        # якщо немає — повертає None і GIF усе одно зібрано (білд не падає).
        if result is not None:
            assert result == mp4
            assert os.path.exists(mp4) and os.path.getsize(mp4) > 0


def test_walkthrough_builds_and_renders():
    """walkthrough «код ↔ масив»: журнал будується, обидва рівні рендеряться."""
    steps = build_steps(_ARR)
    kinds = {s["kind"] for s in steps}
    assert {"init", "pass_start", "test", "new_min", "keep", "swap", "self_swap",
            "final"} <= kinds
    assert any(s["hl"] for s in steps)          # десь є підсвічування рядків коду

    shown = pick_illustrative(steps)
    assert len(shown) < len(steps)              # кадри «перевірка» й «початок проходу» у сітку не входять
    grid = draw_code_walkthrough_grid(shown, "t", max_value=8)
    assert grid is not None
    plt.close(grid)
    frame = render_code_step(steps[1], max_value=8)
    assert frame is not None
    plt.close(frame)
    assert len(code_legend_handles()) == 4


def test_full_walkthrough_frames_match_journal():
    """Повне трасування INTRO: рівно 29 кадрів, порядок збігається з журналом.

    Це інваріант, на якому стоїть приклад ``examples/06_full_walkthrough.py``
    (старт + 6 початків проходу + 15 порівнянь + 6 обмінів + результат) і
    авто-блок у README.
    """
    _, events = selection_sort_steps(_ARR)
    steps = build_steps(_ARR)
    frames = [s for s in steps if s["kind"] != "test"]
    assert len(frames) == 29

    expected = ["init"]
    for e in events[1:-1]:
        if e["kind"] == "pass_start":
            expected.append("pass_start")
        elif e["kind"] == "compare":
            expected.append("new_min" if e["new_min"] else "keep")
        elif e["kind"] == "swap":
            expected.append("self_swap" if e["self_swap"] else "swap")
    expected.append("final")
    assert [f["kind"] for f in frames] == expected

    # кожен кадр несе свою сиру подію журналу (картинка й текст з одного списку)
    for f in frames:
        assert "event" in f and isinstance(f["event"], dict)
    # лічильники кадрів не спадають — збігаються з монотонним журналом
    counts = [f["event"]["comparisons"] for f in frames]
    assert counts == sorted(counts)


def test_english_labels_complete():
    """Аудит i18n: ПОВНИЙ рендер у режимі en не лишає неперекладених підписів пакета.

    Прогін покриває всі гілки підписів: стандартна версія (новий мінімум /
    лишаємо / справжній обмін / самообмін), мічені дублікати, графік складності,
    панелі коду й легенда. Якщо якийсь кириличний рядок не знайшов перекладу, він
    опиниться в ``missing_translations`` — і тест назве його.
    """
    set_lang("en")
    missing_translations.clear()
    try:
        _, intro = selection_sort_steps(_ARR)
        _, srt = selection_sort_steps(_SORTED)        # усі самообміни

        # текстові підсумки всіх типів подій
        for e in intro + srt:
            step_summary(e)
            step_title(e)
            step_caption(e)
        print_result(intro)

        # усі статичні рисунки
        plt.close(draw_array(_ARR))
        plt.close(draw_array(_DUP, key=_DUP_KEY, label=_DUP_LABEL))
        plt.close(draw_evolution(intro, "t"))
        plt.close(draw_evolution(srt, "t"))            # самообміни
        plt.close(draw_result(intro))
        plt.close(draw_selection_idea(_ARR))
        plt.close(draw_growth(n_max=16))
        for e in intro + srt:
            plt.close(draw_selection_step(e, max_value=8))

        # панелі «код ↔ масив» (усі гілки)
        for steps in (build_steps(_ARR), build_steps(_SORTED)):
            grid = draw_code_walkthrough_grid(pick_illustrative(steps), "t", max_value=8)
            plt.close(grid)
            for s in steps:
                plt.close(render_code_step(s, max_value=8))
        code_legend_handles()

        assert not missing_translations, \
            f"бракує перекладів: {sorted(missing_translations)}"
    finally:
        set_lang("uk")
        missing_translations.clear()


def _run_without_pytest():
    """Мінімальний раннер; на відміну від ядра, ловить БУДЬ-ЯКИЙ виняток."""
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except Exception as exc:  # noqa: BLE001 — smoke: будь-яка помилка = провал
            failures += 1
            print(f"FAIL  {test.__name__}: {type(exc).__name__}: {exc}")
    print(f"\n{len(tests) - failures}/{len(tests)} smoke-тестів пройдено")
    return failures


if __name__ == "__main__":
    sys.exit(1 if _run_without_pytest() else 0)
