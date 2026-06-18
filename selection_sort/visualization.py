"""Візуалізації для навчального розбору сортування прямим вибором.

Сортування вибором «живе» в одному масиві, поділеному на **відсортований
префікс** (ліворуч, зелений) і **несортований суфікс** (праворуч). Тож
центральний образ розбору — **масив стовпчиків**: висота стовпчика дорівнює
значенню елемента, а колір кодує його роль на поточному кроці. Унікальна для
вибору механіка — це **сканування суфікса**: курсор ``j`` біжить праворуч, а
«біжучий мінімум» ``min_idx`` (бурштиновий) перестрибує на кожного нового, ще
меншого кандидата; наприкінці проходу — **рівно один обмін**. Усі складніші
кадри збираються з однієї базової функції :func:`draw_array_state`:

* :func:`draw_array` — нейтральний масив (без стану алгоритму);
* :func:`draw_array_state` — масив у стані одного кроку (малює на переданій осі);
* :func:`draw_selection_step` — головний кадр кроку: стовпчики + лічильники + вердикт;
* :func:`draw_evolution` — зведена сітка станів масиву після кожного проходу;
* :func:`draw_result` — підсумок: відсортований масив + статистика;
* :func:`draw_selection_idea` — інтуїція: один прохід (сканування → мінімум → обмін);
* :func:`draw_growth` — графік складності :math:`n^2` (порівняння) проти :math:`n` (обміни);
* :func:`step_summary` / :func:`show_step` — текстовий підсумок кроку + кадр.

Кольорова мова (єдина для всіх візуалізацій, див. :mod:`selection_sort.style`):

* 🟢 зелений — елемент відсортованого префікса (ліворуч);
* 🟡 бурштиновий — поточний кандидат-мінімум ``min_idx``;
* 🟣 курсор ▲ — поточний ``j``, що сканує суфікс;
* 🔴 червоний (зі стрілкою ↔) — пара обміну ``arr[i] ↔ arr[min_idx]``;
* 🔵 синій — елемент, що щойно став на місце;
* ⬜ сіро-синій — несортований суфікс (праворуч).
"""

from __future__ import annotations

from typing import Callable, List, Optional, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np

from .core import Event
from .i18n import t
from .style import (
    AMBER_EDGE,
    BAR_EDGE,
    BAR_LABEL,
    BAR_MIN,
    BAR_PLACED,
    BAR_SORTED,
    BAR_SWAP,
    BAR_UNSORTED,
    BLUE_TXT,
    BOUNDARY_COLOR,
    CURVE_LINEAR,
    CURVE_LINEARITHMIC,
    CURVE_QUADRATIC,
    FIGURE_DPI,
    GREEN_TXT,
    HEADER_TXT,
    MUTED_TXT,
    SCAN_COLOR,
    SUBLABEL_TXT,
    SWAP_COLOR,
    TEXT_DARK,
    TEXT_FORMULA,
    configure_style,
)

# :func:`configure_style` лишається доступною з цього модуля задля зручності
# (приклади імпортують її саме звідси), але визначена в :mod:`selection_sort.style`.

__all__ = [
    "configure_style",
    "format_value",
    "array_str",
    "draw_array_state",
    "draw_array",
    "draw_selection_step",
    "draw_evolution",
    "draw_result",
    "draw_selection_idea",
    "draw_growth",
    "step_title",
    "step_caption",
    "step_summary",
    "show_step",
    "print_result",
]

Key = Callable[[object], float]
Label = Callable[[object], str]


# ---------------------------------------------------------------------------
# Допоміжні форматувальники
# ---------------------------------------------------------------------------
def format_value(v: object) -> str:
    """Форматує значення без зайвих нулів (``7`` замість ``7.0``)."""
    if isinstance(v, float) and v.is_integer():
        return f"{int(v)}"
    if isinstance(v, (int, float)):
        return f"{v:g}"
    return str(v)


def _key(key: Optional[Key]) -> Key:
    return key if key is not None else (lambda x: x)


def _label(label: Optional[Label], key: Key) -> Label:
    return label if label is not None else (lambda x: format_value(key(x)))


def array_str(array: Sequence, label: Optional[Label] = None,
              key: Optional[Key] = None) -> str:
    """Масив одним рядком: ``[5, 3, 8, 4, 2]`` (через підписи елементів)."""
    keyf = _key(key)
    lab = _label(label, keyf)
    return "[" + ", ".join(lab(x) for x in array) + "]"


# ---------------------------------------------------------------------------
# Базова панель: масив стовпчиків (малює на переданій осі)
# ---------------------------------------------------------------------------
def draw_array_state(
    ax,
    array: Sequence,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    green_to: int = 0,
    boundary: Optional[int] = None,
    min_idx: Optional[int] = None,
    scan: Optional[int] = None,
    swap_with: Optional[int] = None,
    placed: Optional[int] = None,
    max_value: Optional[float] = None,
    show_index: bool = True,
    value_fs: float = 11.0,
    index_fs: float = 9.0,
) -> None:
    """Малює масив стовпчиків у стані одного кроку на осі ``ax``.

    :param key: функція висоти стовпчика (типово — сам елемент).
    :param label: функція підпису стовпчика (типово — значення без нулів).
    :param green_to: індекси ``[0, green_to)`` належать відсортованому префіксу
        (зелені), якщо їх не перекриває інший стан.
    :param boundary: індекс межі «префікс | суфікс» (``i``) — малюється
        пунктирною вертикаллю; ``None`` — межі не показуємо.
    :param min_idx: індекс поточного кандидата-мінімуму (бурштиновий).
    :param scan: індекс ``j``, що сканує суфікс зараз (курсор ▲ + обведення).
    :param swap_with: індекс партнера обміну ``min_idx`` (червоний + стрілка ↔
        до ``placed``).
    :param placed: індекс, куди щойно став мінімум (синій).
    :param max_value: спільна верхня межа висоти для всіх кадрів (щоб стовпчики
        не «стрибали» між кадрами анімації); типово — максимум цього масиву.

    Пріоритет кольорів стовпчика: ``placed`` (синій) → ``swap_with`` (червоний)
    → ``min_idx`` (бурштиновий) → префікс (зелений) → суфікс (сіро-синій).
    """
    keyf = _key(key)
    lab = _label(label, keyf)
    heights = [float(keyf(x)) for x in array]
    n = len(array)
    vmax = float(max_value) if max_value is not None else (max(heights) if heights else 1.0)
    vmax = vmax or 1.0
    top = vmax * 1.34
    inside_cut = 0.16 * vmax

    # пунктирна межа «префікс | суфікс»
    if boundary is not None and 0 < boundary < n:
        ax.axvline(boundary - 0.5, color=BOUNDARY_COLOR, linestyle=(0, (4, 3)),
                   linewidth=1.3, zorder=1)

    xs = list(range(n))
    for idx in range(n):
        h = heights[idx]
        if idx == placed:
            color = BAR_PLACED
        elif idx == swap_with:
            color = BAR_SWAP
        elif idx == min_idx:
            color = BAR_MIN
        elif idx < green_to:
            color = BAR_SORTED
        else:
            color = BAR_UNSORTED
        edge = SCAN_COLOR if idx == scan else BAR_EDGE
        lw = 2.6 if idx == scan else 1.2
        ax.bar(idx, h, width=0.74, color=color, edgecolor=edge, linewidth=lw, zorder=3)

        text = lab(array[idx])
        if h >= inside_cut:
            ax.text(idx, h - 0.012 * vmax, text, ha="center", va="top",
                    fontsize=value_fs, color=BAR_LABEL, fontweight="bold", zorder=4)
        else:
            ax.text(idx, h + 0.012 * vmax, text, ha="center", va="bottom",
                    fontsize=value_fs, color=TEXT_DARK, fontweight="bold", zorder=4)

    # курсор сканування: трикутник ▲ під стовпчиком j (трохи нижче базової лінії)
    if scan is not None:
        ax.plot([scan], [-0.045 * vmax], marker="^", markersize=11,
                color=SCAN_COLOR, clip_on=False, zorder=5)

    # стрілка обміну ↔ між позиціями placed (i) та swap_with (min_idx)
    if placed is not None and swap_with is not None and placed != swap_with:
        a, b = sorted((placed, swap_with))
        ya = max(heights[a], heights[b]) + 0.13 * vmax
        ax.annotate("", xy=(b, ya), xytext=(a, ya),
                    arrowprops=dict(arrowstyle="<->", color=SWAP_COLOR, lw=2.4),
                    zorder=6)
        ax.text((a + b) / 2, ya + 0.015 * vmax, "↔", ha="center", va="bottom",
                fontsize=14, color=SWAP_COLOR, fontweight="bold", zorder=6)

    ax.set_xlim(-0.7, n - 0.3)
    ax.set_ylim(0, top)
    if show_index:
        ax.set_xticks(xs)
        ax.set_xticklabels([str(i) for i in xs], fontsize=index_fs, color=MUTED_TXT)
        ax.set_xlabel(t("індекс"), fontsize=index_fs + 0.5, color=HEADER_TXT)
    else:
        ax.set_xticks([])
    ax.set_yticks([])
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color(MUTED_TXT)


def draw_array(
    array: Sequence,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    title: Optional[str] = None,
    figsize: Tuple[float, float] = (7, 4.2),
):
    """Малює нейтральний масив стовпчиків (без стану алгоритму).

    :returns: об'єкт ``Figure``.
    """
    fig, ax = plt.subplots(figsize=figsize)
    draw_array_state(ax, array, key=key, label=label)
    ax.set_title(t("Масив (стовпчики — значення елементів)") if title is None else title,
                 fontsize=13)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Текстові заголовки/підписи кроку
# ---------------------------------------------------------------------------
def step_title(event: Event) -> str:
    """Типовий заголовок кадру для події журналу."""
    kind = event["kind"]
    if kind == "init":
        return t("Старт: масив не впорядкований")
    if kind == "pass_start":
        return t("Прохід {i}: шукаємо мінімум суфікса").format(i=event["i"])
    if kind == "compare":
        return t("Прохід {i}: сканування, j = {j}").format(i=event["i"], j=event["j"])
    if kind == "swap":
        return t("Прохід {i}: мінімум на місце").format(i=event["i"])
    return t("Готово: масив відсортовано")


def step_caption(event: Event) -> str:
    """Підпис-вердикт під кадром (що сталося на цьому кроці)."""
    kind = event["kind"]
    if kind == "pass_start":
        return t("межа префікса = {i}; кандидат-мінімум a[{i}] = {v}").format(
            i=event["i"], v=format_value(event["min_val"]))
    if kind == "compare":
        jv, mv = format_value(event["j_val"]), format_value(event["min_val"])
        if event["new_min"]:
            return t("{jv} < {mv} → новий мінімум: min = a[{j}]").format(
                jv=jv, mv=mv, j=event["j"])
        return t("{jv} ≥ {mv} → мінімум не змінюється").format(jv=jv, mv=mv)
    if kind == "swap":
        i = int(event["i"])
        v = format_value(event["placed"])
        if event["self_swap"]:
            return t("мінімум уже на місці (min_idx = {i}) → без обміну").format(i=i)
        return t("обмін a[{i}] ↔ a[{m}]: {v} стало на місце {i}").format(
            i=i, m=int(event["min_idx"]), v=v)
    return ""


def _counters(event: Event) -> str:
    return t("порівнянь: {c}   ·   обмінів: {s}").format(
        c=event["comparisons"], s=event["swaps"])


def _state_args(event: Event) -> dict:
    """Аргументи стану (green_to/boundary/min_idx/…) із події журналу."""
    kind = event["kind"]
    if kind == "pass_start":
        i = int(event["i"])
        return dict(green_to=i, boundary=i, min_idx=i)
    if kind == "compare":
        i = int(event["i"])
        return dict(green_to=i, boundary=i, min_idx=int(event["min_idx"]),
                    scan=int(event["j"]))
    if kind == "swap":
        i = int(event["i"])
        if event["self_swap"]:
            return dict(green_to=i, boundary=i, placed=i)
        return dict(green_to=i, boundary=i, placed=i, swap_with=int(event["min_idx"]))
    if kind == "final":
        return dict(green_to=len(event["array"]))
    return dict(green_to=0)


# ---------------------------------------------------------------------------
# Головний кадр кроку: стовпчики + лічильники + вердикт
# ---------------------------------------------------------------------------
def _caption_color(event: Event) -> str:
    kind = event["kind"]
    if kind == "compare":
        return AMBER_EDGE if event["new_min"] else TEXT_FORMULA
    if kind == "swap":
        return BLUE_TXT if event["self_swap"] else SWAP_COLOR
    if kind == "final":
        return GREEN_TXT
    return TEXT_FORMULA


def draw_selection_step(
    event: Event,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    max_value: Optional[float] = None,
    title: Optional[str] = None,
    figsize: Tuple[float, float] = (7.2, 4.7),
):
    """Головний кадр одного кроку: масив стовпчиків, лічильники й вердикт.

    :param event: подія журналу :func:`selection_sort.core.selection_sort_steps`.
    :returns: об'єкт ``Figure``.
    """
    fig, ax = plt.subplots(figsize=figsize)
    draw_array_state(ax, event["array"], key=key, label=label,
                     max_value=max_value, **_state_args(event))
    ax.set_title(step_title(event) if title is None else title, fontsize=13)

    caption = step_caption(event)
    if caption:
        ax.text(0.5, -0.20, caption, transform=ax.transAxes, ha="center", va="top",
                fontsize=11, color=_caption_color(event), fontweight="bold")
    ax.text(0.5, -0.30, _counters(event), transform=ax.transAxes, ha="center",
            va="top", fontsize=10, color=TEXT_FORMULA)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return fig


# ---------------------------------------------------------------------------
# Зведена сітка станів після кожного проходу
# ---------------------------------------------------------------------------
def _pass_frames(events: List[Event]) -> List[Event]:
    """Кадри для зведення: старт + стан після кожного проходу (подія swap)."""
    return [e for e in events if e["kind"] in ("init", "swap")]


def draw_evolution(
    events: List[Event],
    suptitle: str,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    ncols: int = 3,
):
    """Зведена сітка: стан масиву на старті й після кожного проходу.

    Видно, як зелений відсортований префікс наростає **зліва направо**, а
    несортований суфікс тане справа.

    :param events: повний журнал :func:`selection_sort.core.selection_sort_steps`.
    :returns: об'єкт ``Figure``.
    """
    keyf = _key(key)
    frames = _pass_frames(events)
    max_value = max((float(keyf(x)) for e in events for x in e["array"]), default=1.0)

    count = len(frames)
    nrows = (count + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=(ncols * 3.5, nrows * 3.1))
    axes = axes.flatten() if hasattr(axes, "flatten") else [axes]

    for idx, event in enumerate(frames):
        ax = axes[idx]
        if event["kind"] == "init":
            draw_array_state(ax, event["array"], key=key, label=label,
                             max_value=max_value, show_index=False, value_fs=9.5,
                             green_to=0)
            title = t("Старт")
            caption = t("префікс порожній")
        else:
            i = int(event["i"])
            # після проходу: префікс [0, i+1) уже на місцях; останній — синій
            draw_array_state(ax, event["array"], key=key, label=label,
                             max_value=max_value, show_index=False, value_fs=9.5,
                             green_to=i, placed=i)
            title = t("Прохід {i}").format(i=i)
            v = format_value(event["placed"])
            caption = (t("{v} вже на місці — без обміну").format(v=v)
                       if event["self_swap"]
                       else t("обмін: {v} ← на місце {i}").format(v=v, i=i))
        ax.set_title(title, fontsize=11)
        if caption:
            ax.text(0.5, -0.04, caption, transform=ax.transAxes, ha="center",
                    va="top", fontsize=8.5, color=SUBLABEL_TXT)

    for extra in range(count, len(axes)):
        axes[extra].axis("off")

    last = events[-1]
    fig.suptitle(suptitle, fontsize=14)
    fig.text(0.5, 0.005, t("разом: {c} порівнянь, {s} обмінів").format(
        c=last["comparisons"], s=last["swaps"]),
        ha="center", va="bottom", fontsize=10, color=TEXT_FORMULA)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96), h_pad=2.6)
    return fig


# ---------------------------------------------------------------------------
# Підсумок: відсортований масив + статистика
# ---------------------------------------------------------------------------
def draw_result(
    events: List[Event],
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    title: Optional[str] = None,
    figsize: Tuple[float, float] = (7, 4.4),
):
    """Підсумок: відсортований масив (увесь зелений) + лічильники.

    :returns: об'єкт ``Figure``.
    """
    last = events[-1]
    passes = sum(1 for e in events if e["kind"] == "swap")
    fig, ax = plt.subplots(figsize=figsize)
    draw_array_state(ax, last["array"], key=key, label=label,
                     green_to=len(last["array"]))
    ax.set_title(t("Відсортований масив") if title is None else title, fontsize=13)
    ax.text(0.5, -0.22, t("Результат: {c} порівнянь, {s} обмінів, {p} проходів").format(
        c=last["comparisons"], s=last["swaps"], p=passes),
        transform=ax.transAxes, ha="center", va="top", fontsize=11,
        color=GREEN_TXT, fontweight="bold")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


# ---------------------------------------------------------------------------
# Інтуїція: один прохід (сканування → мінімум → обмін)
# ---------------------------------------------------------------------------
def draw_selection_idea(
    array: Sequence,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    figsize: Tuple[float, float] = (12.0, 4.4),
):
    """Ілюстрація для розділу «Інтуїція»: один прохід у три кадри.

    1) беремо ``a[0]`` за кандидата-мінімум і скануємо весь суфікс;
    2) сканування знаходить справжній мінімум (бурштиновий, курсор у кінці);
    3) один обмін ставить мінімум на початок (синій), префікс росте.

    :returns: об'єкт ``Figure``.
    """
    from .core import selection_sort_steps

    keyf = _key(key)
    _, events = selection_sort_steps(array, key=key)
    max_value = max((float(keyf(x)) for x in array), default=1.0)

    start = next(e for e in events if e["kind"] == "pass_start" and e["i"] == 0)
    compares0 = [e for e in events if e["kind"] == "compare" and e["i"] == 0]
    found = compares0[-1]                         # останнє порівняння — мінімум знайдено
    swap = next(e for e in events if e["kind"] == "swap" and e["i"] == 0)

    fig, axes = plt.subplots(1, 3, figsize=figsize)
    panels = [
        (start, t("1. Беремо a[0] за кандидата-мінімум")),
        (found, t("2. Сканування знаходить мінімум")),
        (swap, t("3. Один обмін — мінімум на місці")),
    ]
    for ax, (event, sub) in zip(axes, panels):
        draw_array_state(ax, event["array"], key=key, label=label,
                         max_value=max_value, show_index=False, value_fs=9.5,
                         **_state_args(event))
        ax.set_title(sub, fontsize=11.5)

    fig.suptitle(t("Один прохід: знайти мінімум і поставити його на початок"), fontsize=14)
    fig.text(0.5, 0.015,
             t("відсортований префікс зліва (зелений) росте на один елемент за прохід"),
             ha="center", va="bottom", fontsize=10, color=SUBLABEL_TXT)
    fig.tight_layout(rect=(0, 0.06, 1, 0.93))
    return fig


# ---------------------------------------------------------------------------
# Графік складності: n² (порівняння) проти n (обміни)
# ---------------------------------------------------------------------------
def draw_growth(
    n_max: int = 32,
    *,
    figsize: Tuple[float, float] = (7.6, 5.0),
):
    """Графік зростання: :math:`n^2` **порівнянь** проти :math:`n` **обмінів**.

    Червона крива — порівняння у вибору (:math:`\\approx n^2/2`, **однаково в
    усіх випадках** — метод не адаптивний), синя — ефективні сортування
    (:math:`\\approx n\\log_2 n`), зелена — **обміни** у вибору
    (:math:`\\le n-1`, тобто :math:`O(n)` — головна перевага методу).

    :returns: об'єкт ``Figure``.
    """
    n = np.arange(1, n_max + 1, dtype=float)
    quad = n * (n - 1) / 2.0
    nlogn = n * np.log2(np.maximum(n, 1.0))
    lin = n - 1

    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(n, quad, color=CURVE_QUADRATIC, linewidth=2.6,
            label=t("вибір — порівнянь ≈ n²/2 (усі випадки)"))
    ax.plot(n, nlogn, color=CURVE_LINEARITHMIC, linewidth=2.6,
            label=t("ефективні сортування ≈ n·log n"))
    ax.plot(n, lin, color=CURVE_LINEAR, linewidth=2.2, linestyle="--",
            label=t("вибір — обмінів ≤ n−1"))

    ax.set_title(t("Скільки операцій? n² порівнянь проти n обмінів"), fontsize=13)
    ax.set_xlabel(t("розмір масиву n"), fontsize=11, color=HEADER_TXT)
    ax.set_ylabel(t("кількість операцій (приблизно)"), fontsize=11, color=HEADER_TXT)
    ax.legend(loc="upper left", fontsize=9.5, frameon=True, framealpha=0.92)
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.margins(x=0.01)
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Текстовий підсумок кроку + кадр
# ---------------------------------------------------------------------------
def step_summary(event: Event, *, label: Optional[Label] = None,
                 key: Optional[Key] = None) -> str:
    """Повертає текстовий підсумок однієї події журналу (що сталося і чому)."""
    arr = array_str(event["array"], label=label, key=key)
    kind = event["kind"]
    if kind == "init":
        return f"{t('Старт: масив не впорядкований')}: {arr}"
    if kind in ("pass_start", "compare", "swap"):
        return f"{step_title(event)}: {step_caption(event)}   {arr}"
    return f"{t('Готово: масив відсортовано')}: {arr}"


def show_step(
    event: Event,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    max_value: Optional[float] = None,
    save_path: Optional[str] = None,
):
    """Друкує текстовий підсумок події та малює головний кадр кроку.

    :param save_path: якщо задано — зберігає кадр у файл.
    :returns: об'єкт ``Figure``.
    """
    print(step_summary(event, label=label, key=key))
    fig = draw_selection_step(event, key=key, label=label, max_value=max_value)
    if save_path:
        fig.savefig(save_path, bbox_inches="tight", dpi=FIGURE_DPI)
    return fig


def print_result(events: List[Event], *, key: Optional[Key] = None,
                 label: Optional[Label] = None) -> None:
    """Друкує підсумок: вхід, вихід і лічильники (формат для консолі/README)."""
    first, last = events[0], events[-1]
    passes = sum(1 for e in events if e["kind"] == "swap")
    print(t("Вхід:  {arr}").format(arr=array_str(first["array"], label=label, key=key)))
    print(t("Вихід: {arr}").format(arr=array_str(last["array"], label=label, key=key)))
    print(t("Порівнянь: {c}   Обмінів: {s}   Проходів: {p}").format(
        c=last["comparisons"], s=last["swaps"], p=passes))
