"""Реалізації сортування прямим вибором (Selection Sort).

Модуль містить три рівні реалізації — від базової «з конспекту» до
навчально-інструментованої:

* :func:`selection_sort` — базова реалізація з конспекту: на кожній зовнішній
  ітерації ``i`` скануємо **весь несортований суфікс** у пошуку найменшого
  елемента (``min_idx``) і одним обміном ставимо його на межу відсортованого
  префікса. Саме її код розібрано в README рядок за рядком.
* :func:`selection_sort_stable` — **стабільний** варіант: замість обміну
  ``arr[i] ↔ arr[min_idx]`` мінімум **виймається**, а блок ``[i..min_idx-1]``
  **зсувається праворуч** на одну позицію, після чого мінімум вставляється на
  позицію ``i``. Це зберігає взаємний порядок рівних ключів (на відміну від
  стандартного вибору, який нестабільний), але ціною :math:`O(n^2)` записів —
  втрачаючи головну перевагу «мінімум обмінів».
* :func:`selection_sort_steps` — інструментована версія для покрокового розбору.
  Повторює логіку базової реалізації **дія в дію**, але після кожної значущої
  події кладе у **журнал подій** знімок стану масиву разом із лічильниками
  порівнянь і обмінів. Саме її використовують візуалізації.

Допоміжні утиліти: :func:`count_operations` (порівняння/обміни без журналу — для
стандартної та стабільної версій), :func:`is_sorted` (перевірка впорядкованості
за ключем).

Сортування прямим вибором працює над **масивом** (списком) і сортує його **на
місці** (``O(1)`` додаткової пам'яті). Його дві ключові властивості:

* **НЕ адаптивне.** Кількість порівнянь — завжди рівно :math:`n(n-1)/2`,
  незалежно від входу: найкращий, середній і гірший випадки однакові. На вже
  відсортованому вході метод НЕ стає швидшим (на відміну від вставок чи
  бульбашки з ранньою зупинкою).
* **Мінімум обмінів.** За весь алгоритм відбувається щонайбільше :math:`n-1`
  обмінів (по одному на прохід, і то лише коли ``min_idx != i``) — найменше
  серед сортувань порівнянням. Це головна перевага вибору, корисна там, де
  запис у пам'ять дорогий.

Стандартний прямий вибір **нестабільний**: обмін ``arr[i] ↔ arr[min_idx]`` може
«перестрибнути» рівні ключі й змінити їхній порядок. Цей модуль НЕ залежить від
``matplotlib`` — ``import selection_sort`` лишається легким.
"""

from __future__ import annotations

from typing import Callable, Dict, Hashable, List, Optional, Sequence

#: Один запис журналу подій :func:`selection_sort_steps` (див. докстрінг функції).
Event = Dict[str, object]


def selection_sort(arr):
    """Базова реалізація сортування прямим вибором (код з конспекту).

    Код навмисно збережено у вигляді «з конспекту» — саме він розібраний у
    README рядок за рядком. Сортує список ``arr`` **на місці** за зростанням і
    повертає його ж.

    Зовнішній цикл ``for i`` лічить проходи: ``arr[i]`` — це перший елемент
    несортованого суфікса (межа відсортованого префікса). Внутрішній цикл
    ``for j`` сканує **весь** суфікс ``[i+1, n)`` і тримає в ``min_idx`` індекс
    найменшого знайденого елемента. Після повного сканування — **рівно один**
    обмін ``arr[i] ↔ arr[min_idx]``: знайдений мінімум стає на межу префікса.

    Складність: :math:`O(n^2)` порівнянь у **всіх** випадках (метод не
    адаптивний), щонайбільше :math:`O(n)` обмінів, :math:`O(1)` додаткової
    пам'яті.
    """
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i+1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr


def _identity(x):
    """Ключ за замовчуванням: сам елемент."""
    return x


def selection_sort_stable(lst, *, key: Optional[Callable[[object], Hashable]] = None):
    """**Стабільний** варіант прямого вибору: зсув блоку замість обміну.

    Відмінність від :func:`selection_sort` — замість обміну ``arr[i] ↔
    arr[min_idx]`` мінімум **виймається**, елементи блоку ``[i..min_idx-1]``
    **зсуваються праворуч** на одну позицію, і мінімум вставляється на позицію
    ``i``. Оскільки умова пошуку строга (``key < ...``), серед рівних ключів
    мінімумом стає **найлівіший**, а зсув зберігає взаємний порядок решти — тож
    рівні ключі ніколи не «перестрибують» одне одного, і сортування лишається
    **стабільним**.

    Платою за стабільність є втрата головної переваги вибору: замість
    :math:`O(n)` обмінів тут :math:`O(n^2)` **записів** (зсуви). Сортує **на
    місці** й повертає той самий список.
    """
    keyf = key if key is not None else _identity
    n = len(lst)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if keyf(lst[j]) < keyf(lst[min_idx]):
                min_idx = j
        # виймаємо мінімум і зсуваємо блок [i..min_idx-1] праворуч на одну позицію
        min_val = lst[min_idx]
        while min_idx > i:
            lst[min_idx] = lst[min_idx - 1]
            min_idx -= 1
        lst[i] = min_val
    return lst


def selection_sort_steps(
    lst: Sequence,
    *,
    key: Optional[Callable[[object], Hashable]] = None,
) -> "tuple[list, List[Event]]":
    """Інструментована вибірка для покрокового розбору.

    Повторює :func:`selection_sort` **дія в дію** — той самий порядок порівнянь
    і той самий єдиний обмін на прохід, — але після кожної значущої події кладе
    у журнал знімок стану масиву. Працює над **копією** ``lst`` (вхід не
    змінюється).

    :param key: функція ключа для порівняння (типово — сам елемент). Дозволяє
        сортувати «мічені» елементи за полем-ключем. Умова пошуку строга
        (``key(a[j]) < key(a[min_idx])``), тож серед рівних ключів мінімумом
        лишається найлівіший; але **обмін** наприкінці проходу все одно може
        «перестрибнути» рівний ключ — саме тому стандартний вибір нестабільний.

    :returns: кортеж ``(result, events)``, де ``result`` — відсортований список,
        а ``events`` — журнал подій. Типи подій (поле ``kind``):

        * ``"init"`` — стартовий знімок (масив як на вході);
        * ``"pass_start"`` — початок проходу ``i``: ``min_idx = i`` (перший
          елемент суфікса стає поточним кандидатом-мінімумом); поле ``min_val`` —
          його значення;
        * ``"compare"`` — одне порівняння ``a[j] < a[min_idx]``: поле ``new_min``
          каже, чи знайдено новий, менший кандидат (тоді ``min_idx`` оновлено на
          ``j``, а ``prev_min_idx`` зберігає попередній); ``j_val`` — значення
          ``a[j]``, ``min_val`` — значення кандидата, з яким порівнювали;
        * ``"swap"`` — кінець проходу: обмін ``a[i] ↔ a[min_idx]`` ставить
          мінімум на межу префікса; поле ``self_swap`` істинне, коли ``min_idx
          == i`` (мінімум уже на місці — «холостий» самообмін, який не рахуємо й
          фізично пропускаємо); ``before`` — масив до обміну, ``placed`` —
          значення, що стало на позицію ``i``;
        * ``"final"`` — підсумок (масив відсортовано).

        Спільні поля будь-якої події: ``array`` (знімок масиву), ``i`` (номер
        проходу), ``j`` (індекс у внутрішньому циклі), ``min_idx`` (індекс
        поточного кандидата-мінімуму), ``sorted_to`` (межа відсортованого
        префікса — скільки елементів уже стоять на місцях), ``comparisons`` і
        ``swaps`` (накопичені лічильники).
    """
    a = list(lst)
    n = len(a)
    keyf = key if key is not None else _identity
    comparisons = 0
    swaps = 0

    def snapshot(kind: str, *, i: Optional[int], j: Optional[int],
                 min_idx: Optional[int], sorted_to: int, **extra: object) -> Event:
        ev: Event = {
            "kind": kind,
            "array": list(a),
            "i": i,
            "j": j,
            "min_idx": min_idx,
            "sorted_to": sorted_to,
            "comparisons": comparisons,
            "swaps": swaps,
        }
        ev.update(extra)
        return ev

    events: List[Event] = [snapshot("init", i=None, j=None, min_idx=None, sorted_to=0)]

    for i in range(n):
        min_idx = i
        # початок проходу: кандидат-мінімум = перший елемент суфікса
        events.append(snapshot(
            "pass_start", i=i, j=None, min_idx=min_idx, sorted_to=i,
            min_val=keyf(a[min_idx])))

        for j in range(i + 1, n):
            j_val = keyf(a[j])
            cand_val = keyf(a[min_idx])
            comparisons += 1
            new_min = j_val < cand_val
            prev_min_idx = min_idx
            if new_min:
                min_idx = j
            events.append(snapshot(
                "compare", i=i, j=j, min_idx=min_idx, sorted_to=i,
                j_val=j_val, min_val=cand_val, new_min=new_min,
                prev_min_idx=prev_min_idx))

        # кінець проходу: один обмін ставить мінімум на межу префікса
        self_swap = min_idx == i
        before = list(a)
        if not self_swap:               # самообмін — холостий запис, пропускаємо
            a[i], a[min_idx] = a[min_idx], a[i]
            swaps += 1
        events.append(snapshot(
            "swap", i=i, j=None, min_idx=min_idx, sorted_to=i + 1,
            before=before, self_swap=self_swap, placed=keyf(a[i])))

    events.append(snapshot("final", i=None, j=None, min_idx=None, sorted_to=n))
    return a, events


def count_operations(
    lst: Sequence,
    *,
    stable: bool = False,
    key: Optional[Callable[[object], Hashable]] = None,
) -> Dict[str, int]:
    """Лічильники методу без журналу: порівняння, обміни/записи, проходи.

    Зручно для таблиць «ціни» алгоритму. Для стандартної версії числа
    гарантовано збігаються з тими, що показано в покрокових кадрах (рахуються
    через :func:`selection_sort_steps`).

    :param stable: рахувати для **стабільного** варіанта (зсув замість обміну).
        Тоді замість ключа ``"swaps"`` повертається ``"writes"`` — кількість
        записів у масив (:math:`O(n^2)`), що показує ціну стабільності.

    :returns: для стандартної версії — ``{"comparisons", "swaps", "passes"}``;
        для стабільної — ``{"comparisons", "writes", "passes"}``. Порівнянь
        завжди рівно :math:`n(n-1)/2`; ``swaps`` :math:`\\le n-1`.
    """
    n = len(lst)
    if not stable:
        _, events = selection_sort_steps(lst, key=key)
        last = events[-1]
        return {
            "comparisons": int(last["comparisons"]),
            "swaps": int(last["swaps"]),
            "passes": n,
        }

    # стабільний варіант: рахуємо порівняння й записи (зсуви + вставка) напряму
    keyf = key if key is not None else _identity
    a = list(lst)
    comparisons = 0
    writes = 0
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            comparisons += 1
            if keyf(a[j]) < keyf(a[min_idx]):
                min_idx = j
        min_val = a[min_idx]
        while min_idx > i:
            a[min_idx] = a[min_idx - 1]
            writes += 1
            min_idx -= 1
        a[i] = min_val
        writes += 1
    return {"comparisons": comparisons, "writes": writes, "passes": n}


def is_sorted(
    lst: Sequence,
    *,
    key: Optional[Callable[[object], Hashable]] = None,
) -> bool:
    """Чи впорядкований ``lst`` за зростанням (за ключем ``key``)?"""
    keyf = key if key is not None else _identity
    return all(keyf(lst[i]) <= keyf(lst[i + 1]) for i in range(len(lst) - 1))
