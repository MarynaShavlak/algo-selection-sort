"""Приклад 6 — ПОВНЕ покрокове трасування основного масиву `[5, 3, 8, 4, 2, 7]`.

На відміну від прикладу 05 (де панелі «код ↔ масив» зведено в одну сітку), тут
кожен кадр зберігається **окремим зображенням** і супроводжується детальним
текстовим поясненням. Для стандартної версії на `INTRO` це рівно **29 кадрів**:
старт (1) + 6 початків проходу + 15 порівнянь + 6 обмінів (справжніх або
самообмінів) + результат (1).

Окрім картинок, приклад САМ генерує markdown-фрагмент усіх 29 кроків і вставляє
його в README між маркерами ``<!-- WALKTHROUGH:START -->`` і
``<!-- WALKTHROUGH:END -->`` (для ``uk`` — у ``README.md``, для ``en`` — у
``README.en.md``). Усі числа (лічильники, значення, індекси) беруться з журналу
подій :func:`selection_sort.core.selection_sort_steps` — **єдиного джерела
правди**; повторний запуск дає байтово той самий результат.

Запуск:  ``python examples/06_full_walkthrough.py``      (uk → docs/images/walkthrough/)
         ``python examples/06_full_walkthrough.py en``   (en → docs/images/en/walkthrough/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import IMG_DIR, LANG, print_saved_location, save_figure

import os

import matplotlib.pyplot as plt  # noqa: E402

from _arrays import INTRO  # noqa: E402

from selection_sort.core import selection_sort_steps  # noqa: E402
from selection_sort.visualization import array_str, configure_style, format_value  # noqa: E402
from selection_sort.walkthrough import build_steps, render_code_step  # noqa: E402

EXAMPLE = INTRO
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_SUBDIR = "walkthrough"
# Префікс шляху до зображень у README (залежить від мови).
_IMG_PREFIX = ("docs/images/en/" if LANG == "en" else "docs/images/") + _SUBDIR + "/"
_README = "README.en.md" if LANG == "en" else "README.md"
_START, _END = "<!-- WALKTHROUGH:START -->", "<!-- WALKTHROUGH:END -->"

# Текстові шаблони пояснень — окремо для кожної мови (по обидва переклади тут,
# тож блок повністю самодостатній і байтово-стабільний). Підписи зображень
# (alt) беруться з title знімка, який build_steps уже переклав поточною мовою.
_TEXT = {
    "uk": {
        "step": "Крок",
        "generating": "Генерую повне покрокове трасування «код ↔ масив»…",
        "saved": "  збережено {n} кадрів у {sub}",
        "readme": "  README-блок ({doc}) оновлено між маркерами WALKTHROUGH.",
        "init": (
            "Початковий масив `{arr}`. Висота стовпчика — це значення елемента, "
            "число під ним — індекс. Усі стовпчики сіро-сині — масив ще не "
            "впорядкований. У коді підсвічено `n = len(arr)` і вхід у цикл проходів."
        ),
        "pass_start": (
            "Прохід `i = {i}`. Скидаємо кандидата-мінімум: `min_idx = {i}` "
            "(бурштиновий стовпчик `a[{i}] = {v}`). Ліворуч — відсортований префікс "
            "із {i} елемент(ів) (зелений), праворуч — несортований суфікс, який "
            "зараз скануватимемо. Підсвічено `for i …` і `min_idx = i`."
        ),
        "new_min": (
            "Прохід `i = {i}`, курсор `j = {j}`. Порівнюємо `a[{j}] = {jv}` з поточним "
            "мінімумом `a[{m}] = {mv}`. Оскільки `{jv} < {mv}`, знайдено меншого "
            "кандидата — «біжучий мінімум» перестрибує на нього: `min_idx = {j}` "
            "(бурштиновий). Підсвічено рядок `min_idx = j`. Порівнянь — {cmp}, обмінів — {swp}."
        ),
        "keep": (
            "Прохід `i = {i}`, курсор `j = {j}`. Порівнюємо `a[{j}] = {jv}` з поточним "
            "мінімумом `a[{m}] = {mv}`. Оскільки `{jv} ≥ {mv}`, менший не знайдений — "
            "мінімум той самий (`min_idx = {m}`). Підсвічено перевірку "
            "`if a[j] < a[min_idx]` (умова хибна). Порівнянь — {cmp}, обмінів — {swp}."
        ),
        "swap": (
            "Кінець проходу `i = {i}`. Сканування суфікса завершено, мінімум — "
            "`a[{m}] = {v}`. Один обмін `a[{i}] ↔ a[{m}]` (червоні стовпчики, стрілка ↔) "
            "ставить його на межу префікса: `{v}` тепер на місці {i} (синій), зелений "
            "префікс виріс до {n}. Підсвічено рядок обміну. Порівнянь — {cmp}, обмінів — {swp}."
        ),
        "self_swap": (
            "Кінець проходу `i = {i}`. Мінімум суфікса вже стоїть на позиції {i} "
            "(`min_idx == {i}`), тож обмін холостий — пропускаємо його (мікрооптимізація). "
            "`{v}` лишається на місці (синій), префікс усе одно виріс до {n}. "
            "Порівнянь — {cmp}, обмінів — {swp}."
        ),
        "final": (
            "Результат: масив відсортовано — `{arr}`. Усього {cmp} порівнянь (рівно "
            "n(n−1)/2 — однаково для будь-якого входу) і лише {swp} обмінів за {passes} "
            "проходи(-ів). Підсвічено `return arr`."
        ),
    },
    "en": {
        "step": "Step",
        "generating": "Generating the full step-by-step code ↔ array trace…",
        "saved": "  saved {n} frames to {sub}",
        "readme": "  README block ({doc}) updated between the WALKTHROUGH markers.",
        "init": (
            "The initial array `{arr}`. A bar's height is the element's value, the "
            "number below it is the index. All bars are slate — the array is not "
            "ordered yet. In the code, `n = len(arr)` and the entry into the pass "
            "loop are highlighted."
        ),
        "pass_start": (
            "Pass `i = {i}`. We reset the minimum candidate: `min_idx = {i}` "
            "(the amber bar `a[{i}] = {v}`). To the left is the sorted prefix of {i} "
            "element(s) (green), to the right is the unsorted suffix we are about to "
            "scan. `for i …` and `min_idx = i` are highlighted."
        ),
        "new_min": (
            "Pass `i = {i}`, cursor `j = {j}`. We compare `a[{j}] = {jv}` with the current "
            "minimum `a[{m}] = {mv}`. Since `{jv} < {mv}`, a smaller candidate is found — "
            "the running minimum jumps to it: `min_idx = {j}` (amber). The line "
            "`min_idx = j` is highlighted. Comparisons — {cmp}, swaps — {swp}."
        ),
        "keep": (
            "Pass `i = {i}`, cursor `j = {j}`. We compare `a[{j}] = {jv}` with the current "
            "minimum `a[{m}] = {mv}`. Since `{jv} ≥ {mv}`, nothing smaller is found — the "
            "minimum stays (`min_idx = {m}`). The check `if a[j] < a[min_idx]` is "
            "highlighted (the condition is false). Comparisons — {cmp}, swaps — {swp}."
        ),
        "swap": (
            "End of pass `i = {i}`. The suffix scan is done, the minimum is `a[{m}] = {v}`. "
            "One swap `a[{i}] ↔ a[{m}]` (red bars, the ↔ arrow) puts it on the prefix "
            "boundary: `{v}` is now at position {i} (blue), the green prefix grew to {n}. "
            "The swap line is highlighted. Comparisons — {cmp}, swaps — {swp}."
        ),
        "self_swap": (
            "End of pass `i = {i}`. The suffix minimum already sits at position {i} "
            "(`min_idx == {i}`), so the swap is idle — we skip it (a micro-optimization). "
            "`{v}` stays in place (blue), the prefix still grew to {n}. "
            "Comparisons — {cmp}, swaps — {swp}."
        ),
        "final": (
            "Result: the array is sorted — `{arr}`. In total {cmp} comparisons (exactly "
            "n(n−1)/2 — the same for any input) and only {swp} swaps over {passes} pass(es). "
            "`return arr` is highlighted."
        ),
    },
}
T = _TEXT[LANG]


def explain(step: dict, passes: int) -> str:
    """Текстове пояснення кадру — усі числа з події журналу (`step['event']`)."""
    kind, ev = step["kind"], step["event"]
    if kind == "init":
        return T["init"].format(arr=array_str(ev["array"]))
    if kind == "pass_start":
        return T["pass_start"].format(i=ev["i"], v=format_value(ev["min_val"]))
    if kind in ("new_min", "keep"):
        return T[kind].format(
            i=ev["i"], j=int(ev["j"]), m=int(ev["prev_min_idx"]),
            jv=format_value(ev["j_val"]), mv=format_value(ev["min_val"]),
            cmp=ev["comparisons"], swp=ev["swaps"])
    if kind == "swap":
        i = int(ev["i"])
        return T["swap"].format(
            i=i, m=int(ev["min_idx"]), v=format_value(ev["placed"]), n=i + 1,
            cmp=ev["comparisons"], swp=ev["swaps"])
    if kind == "self_swap":
        i = int(ev["i"])
        return T["self_swap"].format(
            i=i, v=format_value(ev["placed"]), n=i + 1,
            cmp=ev["comparisons"], swp=ev["swaps"])
    return T["final"].format(
        arr=array_str(ev["array"]), cmp=ev["comparisons"], swp=ev["swaps"],
        passes=passes)


def build_markdown(frames: list, passes: int) -> str:
    """Markdown-фрагмент усіх кадрів: підзаголовок + зображення + пояснення."""
    parts = []
    for nn, step in enumerate(frames):
        img = f"{_IMG_PREFIX}step_{nn:02d}.png"
        alt = step["title"]
        parts.append(
            f"#### {T['step']} {nn:02d}\n\n"
            f"![{alt}]({img})\n\n"
            f"{explain(step, passes)}")
    return "\n\n".join(parts) + "\n"


def update_readme(block: str) -> str:
    """Ідемпотентно вставляє ``block`` між маркерами WALKTHROUGH у README."""
    path = os.path.join(_ROOT, _README)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if _START not in text or _END not in text:
        raise SystemExit(f"маркери {_START}/{_END} не знайдено у {_README}")
    head = text.split(_START, 1)[0]
    tail = text.split(_END, 1)[1]
    new_text = f"{head}{_START}\n\n{block}\n{_END}{tail}"
    if new_text != text:                      # не торкаємось файлу, якщо нічого не змінилось
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new_text)
    return path


def main() -> None:
    configure_style()
    print(T["generating"])

    arr = EXAMPLE.data
    max_value = max(arr)

    # журнал подій — єдине джерело правди; з нього ж build_steps робить знімки
    _, events = selection_sort_steps(arr)
    steps = build_steps(arr)

    # лишаємо все, КРІМ кадрів «перевірка» (test):
    # init + pass_start + new_min/keep + swap/self_swap + final
    frames = [s for s in steps if s["kind"] != "test"]
    assert len(frames) == 29, (
        f"очікували 29 кадрів (старт + 6 початків проходу + 15 порівнянь + "
        f"6 обмінів + результат), отримали {len(frames)}")

    # порядок кадрів мусить точно повторювати порядок подій журналу
    expected = ["init"]
    for e in events[1:-1]:
        if e["kind"] == "pass_start":
            expected.append("pass_start")
        elif e["kind"] == "compare":
            expected.append("new_min" if e["new_min"] else "keep")
        elif e["kind"] == "swap":
            expected.append("self_swap" if e["self_swap"] else "swap")
    expected.append("final")
    assert [f["kind"] for f in frames] == expected, \
        "порядок кадрів не збігається з порядком подій журналу"

    passes = sum(1 for f in frames if f["kind"] in ("swap", "self_swap"))

    # 1) кожен кадр — окремим файлом docs/images[/en]/walkthrough/step_NN.png
    for nn, step in enumerate(frames):
        fig = render_code_step(step, max_value=max_value)
        save_figure(fig, f"{_SUBDIR}/step_{nn:02d}.png")
        plt.close(fig)
    print(T["saved"].format(n=len(frames), sub=os.path.join(_SUBDIR, "")))

    # 2) авто-генерація README-блоку (ідемпотентно, між маркерами)
    block = build_markdown(frames, passes)
    update_readme(block)
    print(T["readme"].format(doc=_README))

    print_saved_location()


if __name__ == "__main__":
    main()
