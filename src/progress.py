"""One progress line for long loops: 'label [#####.....] 412/3427 (12%) elapsed 8m, ETA 57m'.
Usage: p = Progress(n, "LAMOST"); in the loop: p.tick() (prints every `every` items and at the end)."""
import time


class Progress:
    def __init__(self, n, label, every=None):
        self.n, self.label, self.i, self.t0 = n, label, 0, time.time()
        self.every = every or max(1, n // 50)

    def tick(self, k=1):
        self.i += k
        if self.i % self.every == 0 or self.i >= self.n:
            el = time.time() - self.t0
            eta = el / self.i * (self.n - self.i) if self.i else float("nan")
            bar = "#" * int(20 * self.i / max(self.n, 1))
            print(f"  {self.label} [{bar:<20}] {self.i}/{self.n} ({100 * self.i / max(self.n, 1):.0f}%) "
                  f"elapsed {el / 60:.0f}m, ETA {eta / 60:.0f}m", flush=True)
