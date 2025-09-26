# benchmark.py — Порівняння BM, KMP, Rabin–Karp з timeit
from __future__ import annotations
import argparse, timeit, random
from pathlib import Path
from algorithms import boyer_moore_search, kmp_search, rabin_karp_search

def load_text(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="ignore")

def auto_patterns(text: str, size: int = 20):
    if len(text) < size + 10:
        size = max(5, len(text)//2 or 5)
    start = max(0, (len(text) // 2) - (size // 2))
    present = text[start:start+size]
    if not present.strip():
        # якщо в середині пробіли — візьмемо з початку
        present = text[:size]
    # згенеруємо фальшивий шаблон шляхом невеликої мутації
    if not present:
        present = "abcabcabcabcabcabcab"
    fake_char = chr((ord(present[-1]) + 1) % 255)
    absent = present[:-1] + fake_char
    if present == absent:
        absent = present + "_x"
    return present, absent

def bench_one(text: str, pattern: str, repeat: int, number: int):
    tests = {
        "Boyer-Moore": lambda: boyer_moore_search(text, pattern),
        "KMP":         lambda: kmp_search(text, pattern),
        "Rabin-Karp":  lambda: rabin_karp_search(text, pattern),
    }
    results = {}
    for name, fn in tests.items():
        t = timeit.timeit(fn, number=number)
        results[name] = t
    # усереднюємо по repeat разів
    if repeat > 1:
        for name, fn in tests.items():
            t_sum = 0.0
            for _ in range(repeat-1):
                t_sum += timeit.timeit(fn, number=number)
            results[name] = (results[name] + t_sum) / repeat
    return results

def pretty_table(title: str, present_r: dict, absent_r: dict):
    print(f"\n=== {title} ===")
    print(f"{'Алгоритм':<12} | {'Існуючий (с)':>14} | {'Вигаданий (с)':>14}")
    print("-"*45)
    for name in ["Boyer-Moore", "KMP", "Rabin-Karp"]:
        p = present_r[name]
        a = absent_r[name]
        print(f"{name:<12} | {p:>14.6f} | {a:>14.6f}")

def pick_fastest(res: dict) -> str:
    return min(res, key=res.get)

def main():
    ap = argparse.ArgumentParser(description="Порівняння BM, KMP, Rabin–Karp")
    ap.add_argument("--file1", required=True, help="Шлях до статті 1 (.txt)")
    ap.add_argument("--file2", required=True, help="Шлях до статті 2 (.txt)")
    ap.add_argument("--present", help="Підрядок, що існує в текстах")
    ap.add_argument("--absent", help="Підрядок, якого немає в текстах")
    ap.add_argument("--repeat", type=int, default=3, help="К-сть повторів усереднення (default: 3)")
    ap.add_argument("--number", type=int, default=5, help="Запусків у timeit за замір (default: 5)")
    args = ap.parse_args()

    text1 = load_text(Path(args.file1))
    text2 = load_text(Path(args.file2))

    if args.present and args.absent:
        present, absent = args.present, args.absent
    else:
        present, absent = auto_patterns(text1)  # обираємо з першого тексту

    print(f"Шаблони: present='{present[:30]}...' | absent='{absent[:30]}...'")
    # Бенчі для file1
    pres1 = bench_one(text1, present, args.repeat, args.number)
    abs1  = bench_one(text1, absent,  args.repeat, args.number)
    pretty_table("Файл 1", pres1, abs1)
    fastest1 = pick_fastest({k: pres1[k] + abs1[k] for k in pres1})

    # Бенчі для file2
    pres2 = bench_one(text2, present, args.repeat, args.number)
    abs2  = bench_one(text2, absent,  args.repeat, args.number)
    pretty_table("Файл 2", pres2, abs2)
    fastest2 = pick_fastest({k: pres2[k] + abs2[k] for k in pres2})

    # Агрегований підсумок
    total = {
        "Boyer-Moore": pres1["Boyer-Moore"] + abs1["Boyer-Moore"] + pres2["Boyer-Moore"] + abs2["Boyer-Moore"],
        "KMP":         pres1["KMP"]         + abs1["KMP"]         + pres2["KMP"]         + abs2["KMP"],
        "Rabin-Karp":  pres1["Rabin-Karp"]  + abs1["Rabin-Karp"]  + pres2["Rabin-Karp"]  + abs2["Rabin-Karp"],
    }
    overall = pick_fastest(total)
    print("\n=== Підсумок ===")
    print(f"Найшвидший для файлу 1: {fastest1}")
    print(f"Найшвидший для файлу 2: {fastest2}")
    print(f"Загалом найшвидший:     {overall}")

if __name__ == "__main__":
    main()
