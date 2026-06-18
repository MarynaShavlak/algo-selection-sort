"""Тести коректності сортування прямим вибором.

Покривають те, про що йдеться в README:

* стандартна, стабільна та інструментована версії дають **той самий результат,
  що й вбудований ``sorted()``** — на всіх навчальних інстансах і на серії
  випадкових масивів;
* **НЕадаптивність**: кількість порівнянь — завжди рівно :math:`n(n-1)/2`,
  незалежно від входу (найкращий = середній = гірший);
* **мінімум обмінів**: справжніх обмінів щонайбільше :math:`n-1`;
* **(не)стабільність**: стандартна версія може переставити рівні ключі
  (ловимо це на конкретному інстансі), а :func:`selection_sort_stable` —
  стабільна (звірка зі ``sorted(items, key=...)``);
* крайові випадки: порожній масив, один елемент, усі однакові, вже
  відсортований, зворотно відсортований;
* інструментована версія (:func:`selection_sort_steps`) повторює стандартну дія
  в дію, а її журнал подій внутрішньо узгоджений.

Запуск::

    pytest                       # якщо встановлено pytest
    python tests/test_core.py    # без pytest (вбудований раннер)
"""

from __future__ import annotations

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from selection_sort import (  # noqa: E402
    count_operations,
    is_sorted,
    selection_sort,
    selection_sort_stable,
    selection_sort_steps,
)

# --- навчальні інстанси (ті самі, що в examples/_arrays.py) ------------------
INTRO = [5, 3, 8, 4, 2, 7]
SORTED = [1, 2, 3, 4, 5, 6]
REVERSED = [6, 5, 4, 3, 2, 1]
ALL_EQUAL = [7, 7, 7, 7]
WITH_NEG = [3, -2, 0, -5, 8, -2, 1]
INSTANCES = [INTRO, SORTED, REVERSED, ALL_EQUAL, WITH_NEG, [], [42], [2, 1]]


def _tagged(values):
    """``[3, 1, 3]`` → ``[(3, 1), (1, 1), (3, 2)]`` (значення + № копії)."""
    seen, items = {}, []
    for v in values:
        seen[v] = seen.get(v, 0) + 1
        items.append((v, seen[v]))
    return items


_KEY = lambda it: it[0]  # noqa: E731  ключ для мічених елементів (значення, № копії)


def test_standard_matches_sorted():
    """Стандартна версія = вбудований sorted() на всіх інстансах."""
    for arr in INSTANCES:
        assert selection_sort(list(arr)) == sorted(arr), arr


def test_stable_matches_sorted():
    """Стабільний варіант = вбудований sorted() на всіх інстансах."""
    for arr in INSTANCES:
        assert selection_sort_stable(list(arr)) == sorted(arr), arr


def test_steps_result_matches_sorted():
    """Інструментована версія = sorted()."""
    for arr in INSTANCES:
        result, _ = selection_sort_steps(arr)
        assert result == sorted(arr), arr


def test_all_three_versions_agree():
    """Стандартна, стабільна та інструментована дають однаковий результат."""
    for arr in INSTANCES:
        base = selection_sort(list(arr))
        stable = selection_sort_stable(list(arr))
        steps, _ = selection_sort_steps(arr)
        assert base == stable == steps == sorted(arr), arr


def test_random_arrays_match_sorted():
    """Серія випадкових масивів: усі версії збігаються зі sorted()."""
    rng = random.Random(20260618)
    for _ in range(200):
        n = rng.randint(0, 25)
        arr = [rng.randint(-50, 50) for _ in range(n)]
        expected = sorted(arr)
        assert selection_sort(list(arr)) == expected
        assert selection_sort_stable(list(arr)) == expected
        result, _ = selection_sort_steps(arr)
        assert result == expected


def test_input_not_mutated_by_steps():
    """selection_sort_steps працює над копією — вхідний список не змінюється."""
    arr = list(INTRO)
    selection_sort_steps(arr)
    assert arr == INTRO


def test_base_sorts_in_place_and_returns_same_list():
    """Стандартна версія сортує НА МІСЦІ й повертає той самий об'єкт-список."""
    arr = list(INTRO)
    result = selection_sort(arr)
    assert result is arr            # той самий об'єкт
    assert arr == sorted(INTRO)     # відсортований на місці


def test_comparisons_always_n_choose_2():
    """НЕадаптивність: порівнянь ЗАВЖДИ рівно n(n-1)/2 — для будь-якого входу."""
    for arr in INSTANCES:
        n = len(arr)
        expected = n * (n - 1) // 2
        assert count_operations(arr)["comparisons"] == expected, arr
        assert count_operations(arr, stable=True)["comparisons"] == expected, arr


def test_sorted_and_reversed_same_comparisons():
    """Найкращий і гірший входи дають ОДНАКОВУ кількість порівнянь (не адаптивний)."""
    assert (count_operations(SORTED)["comparisons"]
            == count_operations(REVERSED)["comparisons"]
            == len(SORTED) * (len(SORTED) - 1) // 2)


def test_swaps_at_most_n_minus_1():
    """Справжніх обмінів щонайбільше n-1 (на всіх інстансах і випадкових)."""
    rng = random.Random(4242)
    arrays = list(INSTANCES) + [[rng.randint(-9, 9) for _ in range(rng.randint(0, 20))]
                                for _ in range(100)]
    for arr in arrays:
        n = len(arr)
        assert count_operations(arr)["swaps"] <= max(0, n - 1), arr


def test_sorted_input_zero_swaps():
    """Вже відсортований вхід: 0 справжніх обмінів (кожен min_idx == i)."""
    stats = count_operations(SORTED)
    assert stats["swaps"] == 0
    assert stats["passes"] == len(SORTED)


def test_all_equal_zero_swaps():
    """Усі однакові: жодного справжнього обміну (строге < — мінімум завжди на i)."""
    assert count_operations(ALL_EQUAL)["swaps"] == 0


def test_standard_selection_can_be_unstable():
    """Стандартний вибір НЕстабільний: ловимо перестановку рівних ключів.

    На ``[5₁, 2₁, 5₂, 2₂, 1₁]`` (за ключем) обмін на проході 0 «перестрибує»
    рівні п'ятірки: результат ставить 5₂ перед 5₁.
    """
    items = _tagged([5, 2, 5, 2, 1])
    result, _ = selection_sort_steps(items, key=_KEY)
    # за КЛЮЧЕМ масив відсортовано правильно...
    assert [v for v, _ in result] == sorted(v for v, _ in items)
    # ...але серед рівних ключів номери копій НЕ всі зростають → нестабільно
    last, stable = {}, True
    for value, copy_no in result:
        if value in last and copy_no < last[value]:
            stable = False
        last[value] = copy_no
    assert not stable, f"очікували НЕстабільний результат, отримали {result}"
    # і прямо: не збігається зі стабільним sorted()
    assert result != sorted(items, key=_KEY)


def test_stable_variant_keeps_order():
    """Стабільний варіант зберігає порядок рівних ключів (звірка зі sorted)."""
    items = _tagged([5, 2, 5, 2, 1, 5, 2, 1])
    result = selection_sort_stable(list(items), key=_KEY)
    assert result == sorted(items, key=_KEY)
    last = {}
    for value, copy_no in result:
        assert copy_no > last.get(value, -1), (value, copy_no)
        last[value] = copy_no


def test_stable_variant_stable_on_random():
    """Стабільний варіант стабільний на серії випадкових мічених масивів."""
    rng = random.Random(777)
    for _ in range(100):
        base = [rng.randint(0, 4) for _ in range(rng.randint(0, 15))]
        items = _tagged(base)
        assert selection_sort_stable(list(items), key=_KEY) == sorted(items, key=_KEY)


def test_count_operations_keys():
    """Стандартна версія звітує 'swaps', стабільна — 'writes' (O(n²))."""
    std = count_operations(REVERSED)
    stb = count_operations(REVERSED, stable=True)
    assert set(std) == {"comparisons", "swaps", "passes"}
    assert set(stb) == {"comparisons", "writes", "passes"}
    # ціна стабільності: записів помітно більше за обміни
    assert stb["writes"] >= std["swaps"]


def test_events_journal_consistency():
    """Журнал подій внутрішньо узгоджений (на ньому стоять усі візуалізації)."""
    _, events = selection_sort_steps(INTRO)
    n = len(INTRO)

    assert events[0]["kind"] == "init"
    assert events[0]["array"] == INTRO
    assert events[0]["comparisons"] == 0 and events[0]["swaps"] == 0
    assert events[-1]["kind"] == "final"
    assert events[-1]["array"] == sorted(INTRO)
    assert events[-1]["sorted_to"] == n

    comparisons = [e for e in events if e["kind"] == "compare"]
    assert len(comparisons) == n * (n - 1) // 2          # усі порівняння завжди

    # рівно n проходів (по одній події swap на прохід)
    swaps_events = [e for e in events if e["kind"] == "swap"]
    assert len(swaps_events) == n
    assert sum(1 for e in events if e["kind"] == "pass_start") == n

    prev_c, prev_s = 0, 0
    for e in events:
        assert e["comparisons"] >= prev_c                # лічильники не спадають
        assert e["swaps"] >= prev_s
        prev_c, prev_s = e["comparisons"], e["swaps"]
        if e["kind"] == "compare":
            # новий мінімум стається тоді й лише тоді, коли a[j] менший за кандидата
            assert e["new_min"] == (e["j_val"] < e["min_val"])

    # обмінів стільки ж, скільки НЕ самообмінів
    real = sum(1 for e in swaps_events if not e["self_swap"])
    assert events[-1]["swaps"] == real


def test_edge_cases():
    """Крайові випадки: порожній масив, один елемент, усі однакові."""
    for arr in ([], [42], ALL_EQUAL):
        assert selection_sort(list(arr)) == sorted(arr)
        assert selection_sort_stable(list(arr)) == sorted(arr)
        result, events = selection_sort_steps(arr)
        assert result == sorted(arr)
        assert events[0]["kind"] == "init" and events[-1]["kind"] == "final"


def test_is_sorted():
    assert is_sorted([1, 2, 3, 3, 4])
    assert is_sorted([])
    assert is_sorted([5])
    assert not is_sorted([1, 3, 2])
    assert is_sorted(_tagged([1, 1, 2, 3]), key=_KEY)


def _run_without_pytest():
    """Мінімальний раннер на випадок, якщо pytest не встановлено."""
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except AssertionError as exc:
            failures += 1
            print(f"FAIL  {test.__name__}: {exc}")
    print(f"\n{len(tests) - failures}/{len(tests)} тестів пройдено")
    return failures


if __name__ == "__main__":
    sys.exit(1 if _run_without_pytest() else 0)
