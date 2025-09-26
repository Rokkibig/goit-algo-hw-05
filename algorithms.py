# algorithms.py — Реалізації пошуку підрядка: Boyer–Moore, KMP, Rabin–Karp
from __future__ import annotations
from typing import List


# -------- KMP --------
def kmp_prefix(pattern: str) -> List[int]:
    pi = [0] * len(pattern)
    j = 0
    for i in range(1, len(pattern)):
        while j > 0 and pattern[i] != pattern[j]:
            j = pi[j - 1]
        if pattern[i] == pattern[j]:
            j += 1
            pi[i] = j
    return pi

def kmp_search(text: str, pattern: str) -> int:
    if not pattern:
        return 0
    pi = kmp_prefix(pattern)
    j = 0
    for i in range(len(text)):
        while j > 0 and text[i] != pattern[j]:
            j = pi[j - 1]
        if text[i] == pattern[j]:
            j += 1
            if j == len(pattern):
                return i - j + 1
    return -1


# -------- Rabin–Karp --------
def rabin_karp_search(text: str, pattern: str, base: int = 256, mod: int = 10**9 + 7) -> int:
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    if m > n:
        return -1

    # Попередній степінь base^(m-1)
    power = 1
    for _ in range(m - 1):
        power = (power * base) % mod

    # Початкові геші
    hash_t = 0
    hash_p = 0
    for i in range(m):
        hash_t = (hash_t * base + ord(text[i])) % mod
        hash_p = (hash_p * base + ord(pattern[i])) % mod

    # Сковзаюче вікно
    for i in range(n - m + 1):
        if hash_t == hash_p:
            # Перевірка на співпадіння (уникнути колізій)
            if text[i:i + m] == pattern:
                return i
        if i < n - m:
            hash_t = (hash_t - ord(text[i]) * power) % mod
            hash_t = (hash_t * base + ord(text[i + m])) % mod
            hash_t = (hash_t + mod) % mod
    return -1


# -------- Boyer–Moore (bad character + good suffix) --------
def _bm_bad_char_table(pattern: str):
    table = {ch: -1 for ch in set(pattern)}
    for i, ch in enumerate(pattern):
        table[ch] = i
    return table

def _bm_good_suffix_table(pattern: str):
    m = len(pattern)
    # Наближена імплементація good-suffix + prefix table
    # Побудова масиву зсувів
    shift = [m] * (m + 1)
    border_pos = [0] * (m + 1)

    i, j = m, m + 1
    border_pos[i] = j
    while i > 0:
        while j <= m and pattern[i - 1] != pattern[j - 1 if j - 1 < m else m - 1]:
            if shift[j] == m:
                shift[j] = j - i
            j = border_pos[j]
        i -= 1
        j -= 1
        border_pos[i] = j

    j = border_pos[0]
    for i in range(m + 1):
        if shift[i] == m:
            shift[i] = j
        if i == j:
            j = border_pos[j]
    return shift

def boyer_moore_search(text: str, pattern: str) -> int:
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    if m > n:
        return -1

    bad = _bm_bad_char_table(pattern)
    good = _bm_good_suffix_table(pattern)

    s = 0  # зсув по тексту
    while s <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[s + j]:
            j -= 1
        if j < 0:
            return s
        # bad character shift
        bc_shift = j - bad.get(text[s + j], -1)
        # good suffix shift
        gs_shift = good[j + 1] if j + 1 < len(good) else 1
        s += max(bc_shift, gs_shift)
    return -1
