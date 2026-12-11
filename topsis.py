"""Task 5.2 - TOPSIS. Vectorised implementation (numpy) of the seven approved steps."""
import numpy as np
import config as cfg

def vector_normalize(X):
    """r_ij = x_ij / sqrt(sum_i x_ij^2)"""
    denom = np.sqrt((X ** 2).sum(axis=0))
    return X / denom, denom

def weighted(R, w):
    """v_ij = w_j * r_ij (weight j applied to column j)"""
    return R * w

def ideal_solutions(V, types):
    """A+ / A-: Benefit -> max / min ; Cost -> min / max (per column)."""
    is_benefit = np.array([t == "Benefit" for t in types])
    best = np.where(is_benefit, V.max(axis=0), V.min(axis=0))
    worst = np.where(is_benefit, V.min(axis=0), V.max(axis=0))
    return best, worst

def distances(V, best, worst):
    """Euclidean distances S+ and S-."""
    return np.sqrt(((V - best) ** 2).sum(axis=1)), np.sqrt(((V - worst) ** 2).sum(axis=1))

def closeness(s_plus, s_minus):
    """CC = S- / (S+ + S-)"""
    return s_minus / (s_plus + s_minus)

def rank_desc(cc):
    """Rank 1 = highest CC."""
    order = np.argsort(-cc, kind="stable")
    ranks = np.empty(len(cc), dtype=int); ranks[order] = np.arange(1, len(cc) + 1)
    return ranks

def run_topsis(X, w, types):
    R, denom = vector_normalize(X)
    V = weighted(R, w)
    best, worst = ideal_solutions(V, types)
    sp, sm = distances(V, best, worst)
    cc = closeness(sp, sm)
    return dict(X=X, denom=denom, R=R, V=V, A_plus=best, A_minus=worst,
                S_plus=sp, S_minus=sm, CC=cc, rank=rank_desc(cc))

def topsis_independent_loops(X, w, types):
    """Second implementation using plain Python loops/math (no numpy broadcasting),
    written differently on purpose so a bug in run_topsis cannot hide. Returns CC list."""
    import math
    m, n = len(X), len(X[0])
    denom = [math.sqrt(sum(X[i][j] ** 2 for i in range(m))) for j in range(n)]
    V = [[w[j] * X[i][j] / denom[j] for j in range(n)] for i in range(m)]
    best, worst = [], []
    for j in range(n):
        col = [V[i][j] for i in range(m)]
        if types[j] == "Benefit": best.append(max(col)); worst.append(min(col))
        else: best.append(min(col)); worst.append(max(col))
    cc = []
    for i in range(m):
        sp = math.sqrt(sum((V[i][j] - best[j]) ** 2 for j in range(n)))
        sm = math.sqrt(sum((V[i][j] - worst[j]) ** 2 for j in range(n)))
        cc.append(sm / (sp + sm))
    return cc
