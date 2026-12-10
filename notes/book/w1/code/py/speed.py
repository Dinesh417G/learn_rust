"""Not in the course: Herbert's point in numbers. Heavy work in Python vs one Rust call, and a small job done
1,000,000 times (one border crossing each) vs the same job for the whole list in one crossing.
Run next to mypylib.pyd (the module built from py30/mypylib_now)."""
import time

import mypylib

def t(f):
    s = time.perf_counter(); r = f(); return r, (time.perf_counter() - s) * 1000

print(mypylib.say_hello())
N = 10_000_000
for rnd in (1, 2):
    a, ta = t(lambda: sum(i * i % 7 for i in range(N)))
    b, tb = t(lambda: mypylib.sum_mod7(N))
    assert a == b
    print(f"round {rnd}: sum of i*i % 7 below 10,000,000 = {a:,}: Python {ta:,.0f} ms, Rust {tb:,.1f} ms")
xs = list(range(1_000_000))
for rnd in (1, 2):
    p, tp = t(lambda: [x + 1 for x in xs])
    m, tm = t(lambda: [mypylib.add_one(x) for x in xs])
    o, to = t(lambda: mypylib.add_one_all(xs))
    assert p == m == o
    print(f"round {rnd}: add one to 1,000,000 numbers: Python {tp:.0f} ms, "
          f"Rust 1,000,000 calls {tm:.0f} ms, Rust one call {to:.0f} ms")
