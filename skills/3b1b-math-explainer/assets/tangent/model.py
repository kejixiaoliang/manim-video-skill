"""One abscissa drives both the moving point and the line through the fixed point."""
from math import isclose
import numpy as np

A, Q0, Q1 = 1.5, -4.5, 4.5


def point(x):
    return np.array([x, .18*x*x - 1.1, 0.])


def slope(q):
    # Factored secant slope, extended by continuity at q=A.
    return .18*(A+q)


def tips(q):
    p = point(A)
    d = np.array([1., slope(q), 0.])
    u, v = -5.65 - A, 5.8 - A
    if d[1] > 0:
        u = max(u, (-3.28 - p[1])/d[1])
        v = min(v, (3.2 - p[1])/d[1])
    return p + u*d, p + v*d


if __name__ == '__main__':
    p = point(A)
    qs = [*np.linspace(Q0,Q1,901),*np.linspace(Q1,A,301),A-1e-9,A+1e-9]
    for q in qs:
        l,r = tips(q)
        assert -3.29 < min(l[1],r[1]) <= max(l[1],r[1]) < 3.21
        for x in (A,q):
            assert l[0] < x < r[0]
            np.testing.assert_allclose(l + (x-l[0])/(r[0]-l[0])*(r-l), point(x), atol=1e-10)
        assert isclose(point(q)[1]-p[1]-slope(A)*(q-A), .18*(q-A)**2, abs_tol=1e-12)
    assert slope(-A)==0 and slope(A)==.54
    print(len(qs), "states OK, including coincidence and return")
