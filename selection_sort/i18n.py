# -*- coding: utf-8 -*-
"""Двомовні підписи для візуалізацій (uk за замовчуванням / en).

Замість важкої інфраструктури ``gettext``/``.po`` тут застосовано прийом
**«вихідний рядок — це і є ключ»**: ключем у словнику перекладів виступає сам
український рядок. Наслідки:

* **Мова за замовчуванням лишається байт-у-байт незмінною.** Коли ``LANG == "uk"``,
  :func:`t` повертає аргумент *без жодного пошуку* — український вивід (і всі
  раніше згенеровані рисунки) ідентичні тим, що були б і без i18n узагалі.
* **Відсутній переклад «деградує» безпечно** до вихідного рядка (``_EN.get(s, s)``):
  забули перекласти — отримаєте український підпис, а не ``KeyError`` чи ``"???"``.
* **Нуль інфраструктури** — один Python-файл, жодних білд-кроків.

Оркестратор (скрипти ``examples/``) перемикає мову через :func:`set_lang`
(``"en"`` із аргументів CLI) і кладе рисунки в ``docs/images/en/``. Той самий код
малювання, той самий білдер — змінюється лише глобальний ``LANG``, і всі виклики
:func:`t` всередині повертають переклад. Жодна функція-фігура не знає про мову.

Правила вживання у коді фігур:

* обгортайте **шаблон**, а не результат: ``t("…{x}…").format(x=v)``, ніколи
  ``t(f"…{v}…")`` — інакше ключ щоразу інакший і переклад не знайдеться;
* ключ у :data:`_EN` має збігатися з рядком у коді **символ-у-символ**, включно з
  пробілами, переносами ``\\n``, тире (``–`` en-dash ≠ ``-`` дефіс), стрілками
  (``→``, ``↔``, ``←``) та позначками ``✓``/``✗``/``✔``;
* суто символьні/числові рядки (без жодного українського слова — напр. ``"5 < 3"``)
  у словник НЕ заносимо: :func:`t` поверне їх незмінними, а виглядають вони
  однаково обома мовами.
"""

from __future__ import annotations

import re
from typing import Dict, Set

#: Мова за замовчуванням (= вихідна мова рядків-ключів у коді).
LANG = "uk"

#: Будь-яка кирилична літера — ознака «це український рядок, а не формула/символи».
_CYRILLIC = re.compile(r"[Ѐ-ӿ]")

#: Аудит повноти перекладу: рядки з кирилицею, які в режимі ``en`` НЕ знайшлися в
#: :data:`_EN` (тобто лишилися б українськими). Наповнюється на льоту в :func:`t`;
#: має бути порожнім після повного прогону ``en`` — це й перевіряють тести/збірка.
missing_translations: Set[str] = set()


def set_lang(lang: str) -> None:
    """Встановити мову підписів: ``"uk"`` (типово) або ``"en"``."""
    global LANG
    assert lang in ("uk", "en"), lang
    LANG = lang


def get_lang() -> str:
    """Повернути поточну мову підписів (``"uk"`` або ``"en"``)."""
    return LANG


def t(s: str) -> str:
    """Повернути підпис мовою :data:`LANG` (ключ — вихідний український рядок).

    Для ``LANG == "uk"`` повертає ``s`` без змін (нульовий ризик регресій); для
    ``"en"`` — переклад із :data:`_EN`, а якщо його немає — безпечно сам ``s``.
    Якщо в режимі ``en`` рядок містить кирилицю, але перекладу немає, він
    запам'ятовується в :data:`missing_translations` (мовчазний аудит — не падаємо,
    лише фіксуємо «забутий» ключ).
    """
    if LANG == "uk":
        return s                # мова за замовчуванням: жодного пошуку, байт-у-байт
    out = _EN.get(s)
    if out is None:
        if _CYRILLIC.search(s):
            missing_translations.add(s)   # забутий/неточний ключ — фіксуємо для аудиту
        return s                # відсутній ключ -> безпечно повертаємо вихідний рядок
    return out


# ---------------------------------------------------------------------------
# Словник перекладів (uk -> en).
#
# Згруповано за місцем появи. Шаблони з {плейсхолдерами} перекладені цілком — у
# коді їх викликають як t(шаблон).format(...). НЕ перейменовуйте плейсхолдери:
# їхні імена мусять збігатися з тими, що у виклику .format().
# ---------------------------------------------------------------------------
_EN: Dict[str, str] = {
    # --- visualization: заголовки та підписи масиву ---------------------------
    "Масив (стовпчики — значення елементів)": "Array (bars are the element values)",
    "індекс": "index",
    "Старт: масив не впорядкований": "Start: the array is unsorted",
    "Прохід {i}: шукаємо мінімум суфікса": "Pass {i}: find the minimum of the suffix",
    "Прохід {i}: сканування, j = {j}": "Pass {i}: scanning, j = {j}",
    "Прохід {i}: мінімум на місце": "Pass {i}: put the minimum in place",
    "Готово: масив відсортовано": "Done: the array is sorted",
    "межа префікса = {i}; кандидат-мінімум a[{i}] = {v}":
        "prefix boundary = {i}; minimum candidate a[{i}] = {v}",
    "{jv} < {mv} → новий мінімум: min = a[{j}]":
        "{jv} < {mv} → new minimum: min = a[{j}]",
    "{jv} ≥ {mv} → мінімум не змінюється": "{jv} ≥ {mv} → the minimum stays",
    "мінімум уже на місці (min_idx = {i}) → без обміну":
        "the minimum is already in place (min_idx = {i}) → no swap",
    "обмін a[{i}] ↔ a[{m}]: {v} стало на місце {i}":
        "swap a[{i}] ↔ a[{m}]: {v} reached position {i}",
    "порівнянь: {c}   ·   обмінів: {s}": "comparisons: {c}   ·   swaps: {s}",

    # --- visualization.draw_evolution -----------------------------------------
    "Еволюція: масив після кожного проходу": "Evolution: the array after each pass",
    "Старт": "Start",
    "префікс порожній": "prefix is empty",
    "Прохід {i}": "Pass {i}",
    "{v} вже на місці — без обміну": "{v} already in place — no swap",
    "обмін: {v} ← на місце {i}": "swap: {v} → into position {i}",
    "разом: {c} порівнянь, {s} обмінів": "total: {c} comparisons, {s} swaps",

    # --- visualization.draw_result --------------------------------------------
    "Відсортований масив": "The sorted array",
    "Результат: {c} порівнянь, {s} обмінів, {p} проходів":
        "Result: {c} comparisons, {s} swaps, {p} passes",

    # --- visualization.draw_selection_idea (інтуїція: один прохід) -------------
    "1. Беремо a[0] за кандидата-мінімум": "1. Take a[0] as the minimum candidate",
    "2. Сканування знаходить мінімум": "2. The scan finds the minimum",
    "3. Один обмін — мінімум на місці": "3. One swap — the minimum is in place",
    "Один прохід: знайти мінімум і поставити його на початок":
        "One pass: find the minimum and put it at the front",
    "відсортований префікс зліва (зелений) росте на один елемент за прохід":
        "the sorted prefix on the left (green) grows by one element per pass",

    # --- visualization.draw_growth (графік складності) ------------------------
    "Скільки операцій? n² порівнянь проти n обмінів":
        "How many operations? n² comparisons vs. n swaps",
    "розмір масиву n": "array size n",
    "кількість операцій (приблизно)": "number of operations (approx.)",
    "вибір — порівнянь ≈ n²/2 (усі випадки)":
        "selection — comparisons ≈ n²/2 (all cases)",
    "ефективні сортування ≈ n·log n": "efficient sorts ≈ n·log n",
    "вибір — обмінів ≤ n−1": "selection — swaps ≤ n−1",

    # --- walkthrough: легенда підсвічування коду -------------------------------
    "активний рядок": "active line",
    "новий мінімум (min_idx = j)": "new minimum (min_idx = j)",
    "обмін (arr[i], arr[min_idx] = …)": "swap (arr[i], arr[min_idx] = …)",
    "відсортовано": "sorted",

    # --- walkthrough: заголовки/підписи знімків --------------------------------
    "Старт: масив як на вході": "Start: the array as given",
    "ліворуч ще нічого не відсортовано": "nothing is sorted on the left yet",
    "Прохід {i}: min_idx = {i}": "Pass {i}: min_idx = {i}",
    "кандидат-мінімум = a[{i}] = {v}; скануємо суфікс":
        "minimum candidate = a[{i}] = {v}; scan the suffix",
    "Прохід {i}, j={j}: порівнюємо a[{j}] і a[{m}]":
        "Pass {i}, j={j}: compare a[{j}] and a[{m}]",
    "a[{j}] < a[{m}]?  ({jv} < {mv})": "a[{j}] < a[{m}]?  ({jv} < {mv})",
    "{jv} < {mv} — істина → новий мінімум min_idx = {j} ✔":
        "{jv} < {mv} — true → new minimum min_idx = {j} ✔",
    "{jv} ≥ {mv} — хибність → мінімум той самий":
        "{jv} ≥ {mv} — false → the minimum is unchanged",
    "Прохід {i}: мінімум уже на місці": "Pass {i}: the minimum is already in place",
    "min_idx = {i} → самообмін холостий, пропускаємо":
        "min_idx = {i} → the self-swap is idle, we skip it",
    "Прохід {i}: обмін a[{i}] ↔ a[{m}]": "Pass {i}: swap a[{i}] ↔ a[{m}]",
    "{v} стало на місце {i}; префікс виріс до {n}":
        "{v} reached position {i}; the prefix grew to {n}",
    "Готово": "Done",
    "масив відсортовано за {c} порівнянь і {s} обмінів":
        "the array is sorted in {c} comparisons and {s} swaps",

    # --- _common.print_result (підсумок у консоль) ----------------------------
    "Вхід:  {arr}": "Input:  {arr}",
    "Вихід: {arr}": "Output: {arr}",
    "Порівнянь: {c}   Обмінів: {s}   Проходів: {p}":
        "Comparisons: {c}   Swaps: {s}   Passes: {p}",
    "\nРисунки збережено у: {path}": "\nFigures saved to: {path}",

    # --- examples/00_intuition -------------------------------------------------
    "Збережено рисунки інтуїції: масив і один прохід (сканування → мінімум → обмін).":
        "Saved the intuition figures: the array and one pass (scan → minimum → swap).",

    # --- examples/01_intro -----------------------------------------------------
    "Покроковий розбір масиву {arr}": "Step-by-step walkthrough of the array {arr}",
    "Прохід i = {i}": "Pass i = {i}",
    "  → {verdict};  масив: {arr}": "  → {verdict};  array: {arr}",
    "Журнал: {n} подій ({k} порівнянь, {sw} обмінів, {p} проходів).":
        "Journal: {n} events ({k} comparisons, {sw} swaps, {p} passes).",
    "Звірка: стандартна, стабільна та інструментована версії дають той самий результат, що й sorted() ✓":
        "Cross-check: the standard, stable and instrumented versions all match Python's built-in sorted() ✓",

    # --- examples/02_cases -----------------------------------------------------
    "Найкращий випадок (НЕадаптивність) — вже відсортований масив {arr}":
        "Best case (non-adaptive) — the already sorted array {arr}",
    "Гірший випадок — зворотно відсортований масив {arr}":
        "Worst case — the reverse sorted array {arr}",
    "  порівнянь: {c}   обмінів: {s}": "  comparisons: {c}   swaps: {s}",
    "Порівнянь однаково: {c} = n(n−1)/2 в обох випадках — прямий вибір НЕ адаптивний.":
        "Comparisons are equal: {c} = n(n−1)/2 in both cases — selection sort is NOT adaptive.",
    "Обміни різняться: {a} (відсортований) проти {b} (зворотний) — але обидва ≤ n−1 = {m}.":
        "Swaps differ: {a} (sorted) vs. {b} (reversed) — but both ≤ n−1 = {m}.",

    # --- examples/03_stability -------------------------------------------------
    "Стабільність на масиві з дублікатами": "Stability on an array with duplicates",
    "Вхід (підписи показують початковий порядок рівних ключів):":
        "Input (labels show the original order of equal keys):",
    "Стандартний вибір:   {arr}  → нестабільно ✗ (рівні ключі переставлено)":
        "Standard selection:  {arr}  → unstable ✗ (equal keys reordered)",
    "Стабільний варіант:  {arr}  → стабільно ✓ (порядок рівних збережено)":
        "Stable variant:      {arr}  → stable ✓ (order of equal keys kept)",
    "Висновок: стандартний прямий вибір НЕстабільний; стабільність відновлює варіант зі зсувом.":
        "Conclusion: standard selection sort is NOT stable; the shifting variant restores stability.",
    "Стандартний вибір (нестабільний)": "Standard selection (unstable)",
    "Стабільний варіант (зсув замість обміну)": "Stable variant (shift instead of swap)",
    "Стандартна версія руйнує порядок рівних ключів, стабільна — зберігає":
        "The standard version breaks the order of equal keys, the stable one keeps it",

    # --- examples/04_animations ------------------------------------------------
    "Генерую GIF/MP4-анімації…": "Generating GIF/MP4 animations…",
    "  {name}: {n} кадрів": "  {name}: {n} frames",

    # --- examples/05_code_walkthrough ------------------------------------------
    "Генерую покрокові панелі «код ↔ масив»…":
        "Generating step-by-step code ↔ array panels…",
    "Код ↔ масив: один рядок на кожен крок": "Code ↔ array: one row per step",
    "  {name}: сітка, {n} рядків": "  {name}: grid, {n} rows",
    "  {name}: анімація, {n} кадрів": "  {name}: animation, {n} frames",

    # --- animation.save_animation (діагностика MP4, рідкісні шляхи) ------------
    "  ({name} пропущено — ffmpeg недоступний; pip install imageio-ffmpeg для відео)":
        "  ({name} skipped — ffmpeg unavailable; pip install imageio-ffmpeg for video)",
    "  ({name} пропущено: {err})": "  ({name} skipped: {err})",
}
