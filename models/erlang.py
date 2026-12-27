"""Loi d'Erlang B (cours, chapitre 3) et approximation N = A + k·√A."""
import math


def erlang_b(n, a):
    """Taux de blocage E_N(A), calculé par la forme récursive (stable) :
    B(0) = 1 ; B(k) = A·B(k-1) / (k + A·B(k-1))."""
    if a <= 0:
        return 0.0
    b = 1.0
    for k in range(1, int(n) + 1):
        b = a * b / (k + a * b)
    return b


def trafic_max(n, blocage):
    """Trafic offert maximal (Erl) que N canaux écoulent avec le blocage donné."""
    lo, hi = 0.0, max(1.0, 2.0 * n + 10)
    for _ in range(100):
        mid = (lo + hi) / 2
        if erlang_b(n, mid) > blocage:
            hi = mid
        else:
            lo = mid
    return lo


def canaux_necessaires(a, blocage):
    """Plus petit nombre de canaux N tel que E_N(A) <= blocage."""
    n = 0
    while erlang_b(n, a) > blocage:
        n += 1
    return n


def canaux_approximation(a, blocage):
    """Approximation du cours : N = A + k·√A avec k = -log10(B)."""
    k = -math.log10(blocage)
    return math.ceil(a + k * math.sqrt(a))
