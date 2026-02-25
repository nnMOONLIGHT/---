import sys
import re


def normalize(token: str) -> str:
    """Приводим к нижнему регистру, убираем всё кроме букв и апострофа."""
    token = token.lower()
    return re.sub("[^a-z']", "", token)


class DSU:
    def __init__(self, n: int):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra = self.find(a)
        rb = self.find(b)
        if ra == rb:
            return
        if self.rank[ra] < self.rank[rb]:
            self.parent[ra] = rb
        elif self.rank[ra] > self.rank[rb]:
            self.parent[rb] = ra
        else:
            self.parent[rb] = ra
            self.rank[ra] += 1


def solve() -> None:
    it = iter(sys.stdin)
    try:
        first_line = next(it)
    except StopIteration:
        return

    first_line = first_line.strip()
    if not first_line:
        return

    K = int(first_line)

    text_words: list[str] = []
    word_to_id: dict[str, int] = {}

    # Чтение текста до пустой строки
    for line in it:
        if line.strip() == "":
            break
        for raw in line.strip().split():
            w = normalize(raw)
            if not w:
                continue
            text_words.append(w)
            # В граф попадают только слова длины >= 2
            if len(w) >= 2 and w not in word_to_id:
                word_to_id[w] = len(word_to_id)

    if not word_to_id:
        # Нет ни одного слова длины >= 2 → групп нет, ничего не выводим
        return

    n_words = len(word_to_id)
    id_to_word = [None] * n_words
    for w, idx in word_to_id.items():
        id_to_word[idx] = w

    dsu = DSU(n_words)

    # 1) Пары одинаковой длины, отличающиеся ровно в одной букве:
    #    создаём шаблоны с одной "дыркой" и связываем слова,
    #    которые разделяют один и тот же шаблон.
    pattern_to_id: dict[str, int] = {}
    for idx, w in enumerate(id_to_word):
        L = len(w)
        for i in range(L):
            pattern = w[:i] + "*" + w[i + 1:]
            other = pattern_to_id.get(pattern)
            if other is None:
                pattern_to_id[pattern] = idx
            else:
                dsu.union(idx, other)

    # 2) Пары, длина которых отличается на 1, и длинное = короткое + 'e'/'s'
    for idx, w in enumerate(id_to_word):
        L = len(w)

        # длинное → короткое (удаляем 'e' или 's' в конце)
        if L >= 3 and w[-1] in ("e", "s"):
            short = w[:-1]
            j = word_to_id.get(short)
            if j is not None:
                dsu.union(idx, j)

        # короткое → длинное (добавляем 'e' или 's' в конец)
        for c in ("e", "s"):
            longer = w + c
            j = word_to_id.get(longer)
            if j is not None:
                dsu.union(idx, j)

    # Определяем представителя каждой компоненты (лексикографически минимальное слово)
    root_to_rep: dict[int, str] = {}
    for w, idx in word_to_id.items():
        r = dsu.find(idx)
        cur = root_to_rep.get(r)
        if cur is None or w < cur:
            root_to_rep[r] = w

    # Для каждого вхождения слова в тексте — к какой группе (корню) оно относится
    n_occ = len(text_words)
    occ_group = [-1] * n_occ  # -1 = слово не в графе (длина 0 или 1)
    for i, w in enumerate(text_words):
        if len(w) >= 2:
            idx = word_to_id[w]
            occ_group[i] = dsu.find(idx)

    # Подсчёт контекстной частоты групп
    root_to_freq: dict[int, int] = {r: 0 for r in root_to_rep.keys()}

    for i, g in enumerate(occ_group):
        if g == -1:
            continue
        left = max(0, i - K)
        right = min(n_occ - 1, i + K)
        found_same_group = False
        for j in range(left, right + 1):
            if j == i:
                continue
            if occ_group[j] == g and occ_group[j] != -1:
                found_same_group = True
                break
        if found_same_group:
            root_to_freq[g] += 1

    # Формируем список групп с частотой > 0
    groups: list[tuple[str, int]] = []
    for r, rep in root_to_rep.items():
        freq = root_to_freq.get(r, 0)
        if freq > 0:
            groups.append((rep, freq))

    # Сортировка: по убыванию частоты, при равенстве — по алфавиту представителя
    groups.sort(key=lambda x: (-x[1], x[0]))

    # Вывод
    out_lines = [f"{rep}: {freq}" for rep, freq in groups]
    if out_lines:
        sys.stdout.write("\n".join(out_lines))


if __name__ == "__main__":
    solve()