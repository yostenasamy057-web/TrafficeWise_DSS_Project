"""Task 5.1 - AHP. Pure functions: matrix in -> numbers out (full precision)."""
import numpy as np
import config as cfg

def column_sums(A):
    return A.sum(axis=0)

def normalize(A):
    """Divide every entry by its column sum."""
    return A / column_sums(A)

def weights_row_average(Anorm):
    """Approximate priority vector: mean of each row of the normalized matrix (method used in Excel)."""
    return Anorm.mean(axis=1)

def weights_eigenvector(A):
    """Principal-eigenvector weights (used only as an independent cross-check)."""
    vals, vecs = np.linalg.eig(A)
    k = np.argmax(vals.real)
    v = np.abs(vecs[:, k].real)
    return v / v.sum(), vals[k].real

def consistency(A, w):
    """Return dict: weighted sum vector, consistency vector, lambda_max, CI, RI, CR."""
    n = A.shape[0]
    wsv = A @ w                    # weighted sum vector
    cv = wsv / w                   # consistency vector
    lam = cv.mean()                # lambda_max
    ci = (lam - n) / (n - 1)
    ri = cfg.SAATY_RI[n]
    cr = ci / ri if ri > 0 else 0.0
    return dict(wsv=wsv, cv=cv, lambda_max=lam, CI=ci, RI=ri, CR=cr,
                acceptable=bool(cr < cfg.CR_THRESHOLD))

def run_ahp(A):
    Anorm = normalize(A)
    w = weights_row_average(Anorm)
    out = dict(A=A, col_sums=column_sums(A), Anorm=Anorm, weights=w)
    out.update(consistency(A, w))
    w_eig, lam_eig = weights_eigenvector(A)
    out.update(weights_eig=w_eig, lambda_eig=lam_eig)
    return out
