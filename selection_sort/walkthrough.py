# -*- coding: utf-8 -*-
"""Покрокова візуалізація «код ↔ масив» для сортування прямим вибором.

Кожен крок — це рядок із двох панелей: **ліворуч фрагмент коду з підсвіченими
активними рядками**, праворуч — **масив стовпчиків** саме в цей момент. Колір
рядка коду кодує, що відбувається: 🟡 рядок виконується зараз (цикл / скидання
``min_idx`` / перевірка умови ``if arr[j] < arr[min_idx]``), 🟠 спрацювала гілка
«новий мінімум» (``min_idx = j``), 🔴 обмін наприкінці проходу
(``arr[i], arr[min_idx] = …``), 🔵 самообмін (мінімум уже на місці), 🟢
завершальний стан (масив відсортовано).

Три незалежні блоки + композитор:

* **журнал** (:func:`build_steps`) — переганяє журнал подій
  :func:`selection_sort.core.selection_sort_steps` у список **незмінних знімків**
  із мапою підсвічування та готовими аргументами панелі масиву; знає алгоритм,
  нічого не малює;
* **кодова панель** (:func:`draw_code_panel`) — малює :data:`CODE` і підсвічує
  рядки за мапою ``{індекс: колір}`` зі знімка; нічого не знає про алгоритм;
* **панель масиву** — повторно використовуємо
  :func:`selection_sort.visualization.draw_array_state`;
* **композитор** (:func:`render_code_step`, :func:`draw_code_walkthrough_grid`) —
  складає панелі в одну фігуру / у високу сітку.

Кожне порівняння дає **два знімки**: «перевіряємо ``arr[j] < arr[min_idx]``?»
(інтрига) та «гілка спрацювала» (новий мінімум / лишаємо). Статична сітка
показує лише розв'язки (:func:`pick_illustrative`), повна анімація — обидва.

Двомовність: увесь видимий текст через :func:`selection_sort.i18n.t`; кольори —
зі :mod:`selection_sort.style`. Сам код (:data:`CODE`) — мовно-нейтральний.
"""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Sequence

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle

from .core import selection_sort_steps
from .i18n import t
from .style import (
    AMBER_EDGE,
    BLUE_TXT,
    GREEN_TXT,
    HL_ACTIVE,
    HL_DONE,
    HL_NEWMIN,
    HL_PLACED,
    HL_SWAP,
    SWAP_COLOR,
    TEXT_DARK,
    TEXT_FORMULA,
)
from .visualization import draw_array_state, format_value

__all__ = [
    "CODE",
    "build_steps",
    "pick_illustrative",
    "draw_code_panel",
    "render_code_step",
    "draw_code_walkthrough_grid",
    "code_legend_handles",
]

Key = Callable[[object], float]
Label = Callable[[object], str]

# ---------------------------------------------------------------------------
# «Код як дані»: один елемент списку = один рядок коду. Індекси СТАБІЛЬНІ — саме
# на них посилається мапа підсвічування `hl`. Дослівно повторює базову
# реалізацію `core.selection_sort` (як у конспекті).
# ---------------------------------------------------------------------------
CODE: List[str] = [
    "def selection_sort(arr):",                            # 0
    "    n = len(arr)",                                    # 1
    "    for i in range(n):",                              # 2  ← зовнішній цикл: проходи
    "        min_idx = i",                                 # 3  ← скидаємо кандидата-мінімум
    "        for j in range(i+1, n):",                     # 4  ← внутрішній цикл: сканування суфікса
    "            if arr[j] < arr[min_idx]:",               # 5  ← перевірка (гілка)
    "                min_idx = j",                         # 6  ← гілка «новий мінімум»
    "        arr[i], arr[min_idx] = arr[min_idx], arr[i]",  # 7  ← обмін наприкінці проходу
    "    return arr",                                      # 8
]

# Семантичні набори рядків для `hl` (значення — кольори зі style.py):
_HL_INIT = {1: HL_ACTIVE, 2: HL_ACTIVE}                       # n = len; заходимо в цикл проходів
_HL_PASS = {2: HL_ACTIVE, 3: HL_ACTIVE}                       # прохід i: скидаємо min_idx = i
_HL_TEST = {4: HL_ACTIVE, 5: HL_ACTIVE}                       # внутрішній цикл + перевірка умови
_HL_NEWMIN = {4: HL_ACTIVE, 5: HL_ACTIVE, 6: HL_NEWMIN}       # умова істинна → новий мінімум
_HL_KEEP = {4: HL_ACTIVE, 5: HL_ACTIVE}                       # умова хибна → мінімум той самий
_HL_SWAP = {7: HL_SWAP}                                       # обмін наприкінці проходу
_HL_SELF = {7: HL_PLACED}                                     # самообмін: мінімум уже на місці
_HL_DONE = {8: HL_DONE}                                       # усі проходи завершено → return


# ---------------------------------------------------------------------------
# Блок 1 — журнал кроків (знімки НЕЗМІННІ: складаємо з копій подій core)
# ---------------------------------------------------------------------------
def build_steps(
    array: Sequence,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
) -> List[Dict]:
    """Журнал знімків «код ↔ масив» для покрокових панелей.

    Кожне порівняння розгортається у два знімки: ``test`` (перевіряємо умову —
    кандидат і ``j`` у фокусі) і ``new_min``/``keep`` (гілка спрацювала). На
    початку кожного проходу — ``pass_start`` (``min_idx = i``), наприкінці —
    ``swap`` (справжній обмін) або ``self_swap`` (мінімум уже на місці); на
    старті — ``init``, наприкінці — ``final``. Кожен знімок містить готові
    аргументи для :func:`visualization.draw_array_state` (``array_args``), а
    також **сиру подію** журналу :func:`selection_sort.core.selection_sort_steps`
    під ключем ``event`` — щоб картинка й текстове пояснення йшли з одного
    списку (поля ``i``, ``j``, ``min_idx``, ``j_val``, ``min_val``,
    ``comparisons``, ``swaps``).
    """
    _, events = selection_sort_steps(array, key=key)
    steps: List[Dict] = []

    for event in events:
        kind = event["kind"]
        if kind == "init":
            steps.append({
                "kind": "init",
                "event": event,
                "hl": dict(_HL_INIT),
                "title": t("Старт: масив як на вході"),
                "caption": t("ліворуч ще нічого не відсортовано"),
                "array_args": dict(array=event["array"], green_to=0),
            })
        elif kind == "pass_start":
            i = int(event["i"])
            v = format_value(event["min_val"])
            steps.append({
                "kind": "pass_start",
                "event": event,
                "hl": dict(_HL_PASS),
                "title": t("Прохід {i}: min_idx = {i}").format(i=i),
                "caption": t("кандидат-мінімум = a[{i}] = {v}; скануємо суфікс").format(
                    i=i, v=v),
                "array_args": dict(array=event["array"], green_to=i, boundary=i,
                                   min_idx=i),
            })
        elif kind == "compare":
            i, j = int(event["i"]), int(event["j"])
            prev = int(event["prev_min_idx"])
            jv, mv = format_value(event["j_val"]), format_value(event["min_val"])
            title = t("Прохід {i}, j={j}: порівнюємо a[{j}] і a[{m}]").format(
                i=i, j=j, m=prev)
            # 1) перевірка: кандидат — попередній min_idx, курсор на j
            steps.append({
                "kind": "test",
                "event": event,
                "hl": dict(_HL_TEST),
                "title": title,
                "caption": t("a[{j}] < a[{m}]?  ({jv} < {mv})").format(
                    j=j, m=prev, jv=jv, mv=mv),
                "array_args": dict(array=event["array"], green_to=i, boundary=i,
                                   min_idx=prev, scan=j),
            })
            # 2) гілка спрацювала
            if event["new_min"]:
                steps.append({
                    "kind": "new_min",
                    "event": event,
                    "hl": dict(_HL_NEWMIN),
                    "title": title,
                    "caption": t("{jv} < {mv} — істина → новий мінімум min_idx = {j} ✔").format(
                        jv=jv, mv=mv, j=j),
                    "array_args": dict(array=event["array"], green_to=i, boundary=i,
                                       min_idx=j, scan=j),
                })
            else:
                steps.append({
                    "kind": "keep",
                    "event": event,
                    "hl": dict(_HL_KEEP),
                    "title": title,
                    "caption": t("{jv} ≥ {mv} — хибність → мінімум той самий").format(
                        jv=jv, mv=mv),
                    "array_args": dict(array=event["array"], green_to=i, boundary=i,
                                       min_idx=prev, scan=j),
                })
        elif kind == "swap":
            i = int(event["i"])
            m = int(event["min_idx"])
            v = format_value(event["placed"])
            if event["self_swap"]:
                steps.append({
                    "kind": "self_swap",
                    "event": event,
                    "hl": dict(_HL_SELF),
                    "title": t("Прохід {i}: мінімум уже на місці").format(i=i),
                    "caption": t("min_idx = {i} → самообмін холостий, пропускаємо").format(i=i),
                    "array_args": dict(array=event["array"], green_to=i, boundary=i,
                                       placed=i),
                })
            else:
                steps.append({
                    "kind": "swap",
                    "event": event,
                    "hl": dict(_HL_SWAP),
                    "title": t("Прохід {i}: обмін a[{i}] ↔ a[{m}]").format(i=i, m=m),
                    "caption": t("{v} стало на місце {i}; префікс виріс до {n}").format(
                        v=v, i=i, n=i + 1),
                    "array_args": dict(array=event["array"], green_to=i, boundary=i,
                                       placed=i, swap_with=m),
                })
        else:  # final
            steps.append({
                "kind": "final",
                "event": event,
                "hl": dict(_HL_DONE),
                "title": t("Готово"),
                "caption": t("масив відсортовано за {c} порівнянь і {s} обмінів").format(
                    c=event["comparisons"], s=event["swaps"]),
                "array_args": dict(array=event["array"], green_to=len(event["array"])),
            })
    return steps


def pick_illustrative(steps: List[Dict]) -> List[Dict]:
    """Зріз журналу для СТАТИЧНОЇ сітки: без кадрів «перевірка» і «початок проходу».

    Кадри ``test`` («інтрига» перед перевіркою) та ``pass_start`` (скидання
    ``min_idx``) важливі в анімації, але в статичній сітці подвоювали б рядки.
    Лишаємо ``init``, усі ``new_min``/``keep`` (видно обидві гілки `if`),
    ``swap``/``self_swap`` (єдиний обмін на прохід) та ``final``.
    """
    return [s for s in steps if s["kind"] not in ("test", "pass_start")]


# ---------------------------------------------------------------------------
# Блок 2 — кодова панель (ліворуч)
# ---------------------------------------------------------------------------
def draw_code_panel(ax, highlights: Dict[int, str], code: Sequence[str] = CODE,
                    *, fontsize: float = 10.5) -> None:
    """Малює ``code`` на осі ``ax`` і підсвічує рядки за мапою ``highlights``.

    :param highlights: ``{індекс_рядка: колір_заливки}`` зі знімка журналу.
    Рендер **чистий**: та сама мапа → та сама картинка, без знання про алгоритм.
    """
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    nlines = len(code)
    line_h = 1.0 / nlines
    for i, line in enumerate(code):
        y = 1.0 - (i + 0.5) * line_h
        if i in highlights:
            ax.add_patch(Rectangle((0, y - line_h * 0.46), 1, line_h * 0.92,
                                   facecolor=highlights[i], edgecolor="none", zorder=0))
        ax.text(0.02, y, line, family="monospace", fontsize=fontsize,
                va="center", ha="left", color=TEXT_DARK, zorder=2)


def code_legend_handles() -> List[Patch]:
    """Хендли легенди підсвічування коду (для ``fig.legend``)."""
    return [
        Patch(facecolor=HL_ACTIVE, edgecolor="none", label=t("активний рядок")),
        Patch(facecolor=HL_NEWMIN, edgecolor="none", label=t("новий мінімум (min_idx = j)")),
        Patch(facecolor=HL_SWAP, edgecolor="none", label=t("обмін (arr[i], arr[min_idx] = …)")),
        Patch(facecolor=HL_DONE, edgecolor="none", label=t("відсортовано")),
    ]


def _caption_color(kind: str) -> str:
    """Колір підпису-вердикту за типом кроку."""
    if kind == "new_min":
        return AMBER_EDGE
    if kind == "swap":
        return SWAP_COLOR
    if kind == "self_swap":
        return BLUE_TXT
    if kind == "final":
        return GREEN_TXT
    return TEXT_FORMULA


# ---------------------------------------------------------------------------
# Композитор — одна фігура на крок (анімація) + повна сітка (статика)
# ---------------------------------------------------------------------------
def render_code_step(
    step: Dict,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    max_value: Optional[float] = None,
    figsize=(11.0, 4.1),
    code: Sequence[str] = CODE,
):
    """Один крок → одна фігура ``[код | масив]`` (кадр для анімації).

    :returns: об'єкт ``Figure``.
    """
    fig, (axc, axa) = plt.subplots(
        1, 2, figsize=figsize, gridspec_kw={"width_ratios": [1.32, 1.0]})
    draw_code_panel(axc, step["hl"], code)
    args = dict(step["array_args"])
    arr = args.pop("array")
    draw_array_state(axa, arr, key=key, label=label, max_value=max_value,
                     value_fs=10.5, **args)
    axa.set_title(step["title"], fontsize=11.5)
    if step.get("caption"):
        fig.text(0.5, 0.03, step["caption"], ha="center", va="bottom",
                 fontsize=11, family="monospace", color=_caption_color(step["kind"]))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.14, wspace=0.08)
    return fig


def draw_code_walkthrough_grid(
    steps: List[Dict],
    suptitle: str,
    *,
    key: Optional[Key] = None,
    label: Optional[Label] = None,
    max_value: Optional[float] = None,
    code: Sequence[str] = CODE,
    row_h: float = 3.5,
    width: float = 11.0,
    legend: bool = True,
):
    """Усі ``steps`` в ОДНІЙ високій сітці: рядок = ``[код | масив]``.

    :param steps: журнал (повний або зріз :func:`pick_illustrative`).
    :returns: об'єкт ``Figure``.
    """
    nrow = len(steps)
    fig, axes = plt.subplots(nrow, 2, figsize=(width, row_h * nrow),
                             gridspec_kw={"width_ratios": [1.32, 1.0]})
    if nrow == 1:
        axes = [axes]
    for r, step in enumerate(steps):
        axc, axa = axes[r]
        draw_code_panel(axc, step["hl"], code)
        args = dict(step["array_args"])
        arr = args.pop("array", step["event"]["array"])
        draw_array_state(axa, arr, key=key, label=label, max_value=max_value,
                         value_fs=10.0, **args)
        axa.set_title(step["title"], fontsize=11)
        if step.get("caption"):
            axa.text(0.5, -0.16, step["caption"], transform=axa.transAxes,
                     ha="center", va="top", fontsize=10, family="monospace",
                     color=_caption_color(step["kind"]), clip_on=False)

    fig.suptitle(suptitle, fontsize=14, fontweight="bold")
    if legend:
        fig.legend(handles=code_legend_handles(), loc="lower center", ncol=4,
                   frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, 0.004))
    bottom = 0.03 if legend else 0.01
    fig.tight_layout(rect=(0, bottom, 1, 0.985), h_pad=3.4)
    return fig
