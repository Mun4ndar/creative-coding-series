"""Tree of Life • Episode 02"""
from christmas import WinterNight

night = WinterNight()
gold = "#FFD27C"
ruby = "#FF304D"

night.snow(flakes=720)
night.seed(color=gold, fall=3.2)

tree = night.plant(x=540, y=932)
tree.roots(at=3.2)
tree.grow(levels=22, until=8.8)

for color in (ruby, gold):
    tree.decorate(color, count=32)

tree.lights(turns=5, start=9.3)
tree.star(at=12.3, color=gold)

night.greet(
    "Selamat Natal",
    "Semoga kasih Kristus "
    "menyertai kita semua.",
    at=12.6
)

if __name__ == "__main__":
    night.render(seconds=18, fps=60)
