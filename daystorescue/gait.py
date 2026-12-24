"""How somebody walks through deep snow, as plain numbers: the timing shared by the drawn figures and their scenes.

A `Take` is one short performance at 24 frames a second. A planted foot never slides: the body moves over it, slower as
it sags and faster as it pushes off, so no two steps are quite alike. `fall` is the second at which the snow gives way.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import cached_property

FPS, SUB = 24, 8
ON_GROUND = 0.62  # the share of a stride each foot spends on the ground


def smooth(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def foot(ph: float, step: float) -> tuple[float, float, float]:
    """One foot at `ph` of its stride: metres ahead of the hips, ankle height above firm snow, how far the toe points down."""
    ph %= 1
    span, ahead = 2 * step * ON_GROUND, 0.30 * step / 0.5
    if ph < ON_GROUND:
        u = ph / ON_GROUND
        lift = max(0.0, (u - .80) / .20)
        return (ahead - span * u, .10 + .10 * (1 - smooth(u / .22)) + .07 * lift ** 1.5,
                .60 * lift ** 1.3 - .10 * (1 - smooth(u / .15)))
    u = (ph - ON_GROUND) / (1 - ON_GROUND)
    up = .17 * (1 - u) + .20 * u + .33 * math.sin(math.pi * u ** .80) ** 1.15
    return (ahead - span + span * (.35 * u + .65 * smooth(u)), up,
            .60 * (1 - u) ** 1.2 + .45 * math.sin(math.pi * u) * (1 - u) - .10 * u ** 3)


@dataclass(frozen=True)
class Take:
    dur: float
    step: float = 0.50  # metres
    rate: float = 0.60  # strides (two steps) a second
    start: float = 0.12  # where in the stride it begins
    fall: float | None = None

    @property
    def frames(self) -> int:
        return round(self.dur * FPS)

    def dip(self, t: float) -> float:
        """How far he has dropped into the snow, 0 to 1."""
        if self.fall is None:
            return 0.0
        return smooth((t - self.fall + .04) / .36) * (1 - smooth((t - self.fall - .42) / .95))

    def _rate(self, t: float, ph: float) -> float:
        slow = 1.0
        if self.fall is not None:
            slow = 1 - .62 * smooth((t - self.fall) / .22) * (1 - smooth((t - self.fall - .55) / .75))
        return self.rate * slow * (1 - .07 * t / self.dur) * (1 + .34 * math.sin(4 * math.pi * ph + .9))

    @cached_property
    def _phases(self) -> list[float]:
        out = [self.start]
        for i in range((self.frames + 2) * SUB):
            out.append(out[-1] + self._rate(i / (FPS * SUB), out[-1]) / (FPS * SUB))
        return out

    def phase(self, n: float) -> float:
        return self._phases[max(0, min(len(self._phases) - 1, round(n * SUB)))]

    def way(self, n: float) -> float:
        """Metres walked since frame 0."""
        return 2 * self.step * (self.phase(n) - self.start)

    def camera(self, n: float) -> float:
        """The same way, followed late and smoothly."""
        end = self.way(self.frames)
        got = weight = 0.0
        for k in range(-50, 51):
            m, w = min(self.frames, max(0, n + k)), math.exp(-(k / 20) ** 2)
            got, weight = got + w * (self.way(m) - end * m / self.frames), weight + w
        return end * n / self.frames + .45 * got / weight

    def when(self, ph: float) -> float | None:
        """The second at which the stride reaches `ph`; None if that is before this take or after it."""
        p = self._phases
        if not p[0] <= ph <= p[-1]:
            return None
        return min(range(len(p)), key=lambda q: abs(p[q] - ph)) / (FPS * SUB)

    def prints(self) -> list[tuple[float, float, float, int]]:
        """Every footprint: the second the foot comes down and the one it leaves, metres from the start, which side (-1 near)."""
        out = []
        for k in range(-4, math.ceil(self._phases[-1]) + 2):
            for side, off in ((-1, 0.0), (1, .5)):
                ph = k - off
                a, b = self.when(ph), self.when(ph + ON_GROUND)
                if a is None and ph > self._phases[-1]:
                    continue
                a = -9.0 if a is None else a
                b = b if b is not None else (99.0 if ph + ON_GROUND > self._phases[-1] else -9.0)
                out.append((a, b, 2 * self.step * (ph - self.start) + .31 * self.step / .5, side))
        return out


HAUL = Take(4.4, rate=.56)
WADE = Take(2.6, rate=.60, start=.30, fall=.95)
HERS = Take(4.0, step=.44, rate=.64, start=.42)
ZIP = Take(2.8, rate=0.0)
