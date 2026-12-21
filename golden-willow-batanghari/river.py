"""Describe launches and bursts in seconds and screen coordinates."""

from math import radians, cos, sin


class NightSky:
    def __init__(self, scene):
        self.scene = scene
        self.events = []

    def launch(self, t, x=0, rise=2.2):
        s = Star(self.events, t + rise, 540 + x, 425 if x == 0 else 506)
        s.add(0, "#FFD798", 1, -rise, rise)
        return s

    def render(self, seconds):
        from render import run

        run([event for event in self.events if event[1] < seconds], seconds)


class Star:
    def __init__(self, events, t, x, y):
        self.events, self.t, self.x, self.y = events, t, x, y

    def add(self, effect, color, rays, delay, extra=0, dx=0, dy=0):
        rgb = bytes.fromhex(color[1:])
        self.events.append(
            (effect, self.t + delay, self.x + dx, self.y + dy, rays, *rgb, extra)
        )

    def willow(self, color, rays):
        self.add(1, color, rays, 0)

    def peony(self, color, delay=0, rays=142):
        self.add(2, color, rays, delay)

    def ring(self, color, delay):
        self.add(3, color, 128, delay)

    def sparkle(self, angle, color, delay):
        a = radians(angle + 13)
        r = 267 + 54 * cos(5 * a)
        self.add(4, color, 63, delay, 0, r * cos(a), r * sin(a) + 46)
