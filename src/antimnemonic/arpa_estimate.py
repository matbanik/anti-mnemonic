from __future__ import annotations

import math
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence

BOS = "<s>"
EOS = "</s>"
UNK = "<unk>"

_FALLBACK_D = (0.5, 1.0, 1.5)


def _discounts(count_of_counts: Counter[int]) -> tuple[float, float, float]:
    n1 = count_of_counts.get(1, 0)
    n2 = count_of_counts.get(2, 0)
    n3 = count_of_counts.get(3, 0)
    n4 = count_of_counts.get(4, 0)
    if n1 == 0 or n2 == 0:
        return _FALLBACK_D
    y = n1 / (n1 + 2.0 * n2)
    d1 = 1.0 - 2.0 * y * (n2 / n1)
    if n3 == 0:
        return (max(d1, 0.0), _FALLBACK_D[1], _FALLBACK_D[2])
    d2 = 2.0 - 3.0 * y * (n3 / n2)
    if n4 == 0:
        return (max(d1, 0.0), max(d2, 0.0), _FALLBACK_D[2])
    d3 = 3.0 - 4.0 * y * (n4 / n3)
    return (max(d1, 0.0), max(d2, 0.0), max(d3, 0.0))


def _d_for(count: int, discounts: tuple[float, float, float]) -> float:
    if count <= 0:
        return 0.0
    if count == 1:
        return discounts[0]
    if count == 2:
        return discounts[1]
    return discounts[2]


def tokenize_lines(lines: Iterable[str]) -> list[tuple[str, ...]]:
    sentences: list[tuple[str, ...]] = []
    for line in lines:
        tokens = tuple(part for part in line.strip().split() if part)
        if tokens:
            sentences.append(tokens)
    return sentences


def _log10(value: float) -> str:
    return f"{math.log10(max(value, 1e-99)):.6f}"


def estimate_arpa(sentences: Sequence[tuple[str, ...]], order: int = 5) -> str:
    """Interpolated modified Kneser-Ney ARPA for KenLM query.

    Only observed n-grams are written (plus the unigram vocabulary). Unseen
    histories back off. Discounts fall back to 0.5/1.0/1.5 like lmplz
    --discount_fallback when unique-count statistics are undefined.
    """
    if order < 1:
        raise ValueError("order must be >= 1")
    padded = [(BOS, *sentence, EOS) for sentence in sentences]
    counts: list[Counter[tuple[str, ...]]] = [Counter() for _ in range(order + 1)]
    for sentence in padded:
        for n in range(1, order + 1):
            if len(sentence) < n:
                continue
            for index in range(len(sentence) - n + 1):
                counts[n][sentence[index : index + n]] += 1

    vocab = sorted({token for sentence in padded for token in sentence} | {UNK})
    discounts = [_discounts(Counter(counts[n].values())) for n in range(order + 1)]

    left_contexts: dict[str, set[str]] = defaultdict(set)
    for gram in counts[2]:
        left_contexts[gram[1]].add(gram[0])
    continuation = {word: float(len(ctx)) for word, ctx in left_contexts.items()}
    cont_total = sum(continuation.values()) or 1.0
    vocab_size = max(len(vocab), 1)

    def unigram_prob(word: str) -> float:
        if word == BOS:
            return 1e-12
        interpol = 0.9 * (continuation.get(word, 0.0) / cont_total) + 0.1 / vocab_size
        return interpol

    unigrams = {word: unigram_prob(word) for word in vocab}
    uni_sum = sum(unigrams.values())
    unigrams = {word: value / uni_sum for word, value in unigrams.items()}

    # p[n][history][word] for observed n-grams only; backoff[n][history]
    probs: list[dict[tuple[str, ...], dict[str, float]]] = [{} for _ in range(order + 1)]
    backoffs: list[dict[tuple[str, ...], float]] = [{} for _ in range(order + 1)]
    probs[1][()] = unigrams

    def lower_p(n: int, history: tuple[str, ...], word: str) -> float:
        if n <= 2:
            return unigrams.get(word, unigrams[UNK])
        shorter = history[1:]
        found = probs[n - 1].get(shorter, {}).get(word)
        if found is not None:
            return found
        return lower_p(n - 1, shorter, word)

    for n in range(2, order + 1):
        histories: dict[tuple[str, ...], list[tuple[str, int]]] = defaultdict(list)
        for gram, count in counts[n].items():
            histories[gram[:-1]].append((gram[-1], count))
        d_tuple = discounts[n]
        for history, followers in histories.items():
            hist_count = sum(count for _word, count in followers)
            if hist_count <= 0:
                continue
            n1 = sum(1 for _word, count in followers if count == 1)
            n2 = sum(1 for _word, count in followers if count == 2)
            n3p = sum(1 for _word, count in followers if count >= 3)
            gamma = (d_tuple[0] * n1 + d_tuple[1] * n2 + d_tuple[2] * n3p) / hist_count
            dist: dict[str, float] = {}
            for word, count in followers:
                dist[word] = (
                    max(count - _d_for(count, d_tuple), 0.0) / hist_count
                    + gamma * lower_p(n, history, word)
                )
            total = sum(dist.values())
            if total <= 0:
                continue
            probs[n][history] = {word: value / total for word, value in dist.items()}
            backoffs[n - 1][history] = max(gamma, 1e-12)

    entries: list[list[str]] = [[] for _ in range(order + 1)]
    uni_bo = {history[0]: weight for history, weight in backoffs[1].items() if len(history) == 1}
    for word, prob in sorted(unigrams.items()):
        row = f"{_log10(prob)}\t{word}"
        if order > 1:
            row += f"\t{_log10(uni_bo.get(word, 1.0))}"
        entries[1].append(row)

    for n in range(2, order + 1):
        highest = n == order
        for history, dist in probs[n].items():
            for word, prob in dist.items():
                gram = " ".join((*history, word))
                row = f"{_log10(prob)}\t{gram}"
                if not highest:
                    row += f"\t{_log10(backoffs[n].get((*history, word), 1.0))}"
                entries[n].append(row)
        entries[n].sort()

    lines = ["\\data\\"]
    for n in range(1, order + 1):
        lines.append(f"ngram {n}={len(entries[n])}")
    lines.append("")
    for n in range(1, order + 1):
        lines.append(f"\\{n}-grams:")
        lines.extend(entries[n])
        lines.append("")
    lines.append("\\end\\")
    lines.append("")
    return "\n".join(lines)
