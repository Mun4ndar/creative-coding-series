"""Golden Willow • Batanghari"""
from river import NightSky

sky = NightSky("Batanghari")
gold = "#FFC16A"
jade = "#45F4DB"
rose = "#FF497E"

star = sky.launch(0.1, rise=3.1)
star.willow(gold, rays=390)
star.peony(jade, delay=0.55)
star.ring(rose, delay=0.95)

for i in range(12):
    angle = i * 30
    star.sparkle(angle, gold,
                 delay=1.8 + i/9)

left = sky.launch(8.5, x=-236)
right = sky.launch(9.0, x=236)

left.peony(rose, rays=185)
right.peony(jade, rays=185)

last = sky.launch(10.2, rise=2.1)
last.willow(gold, rays=460)
last.ring("#FFF4CF", delay=0.6)

for i in range(8):
    last.sparkle(i * 45, gold,
                 delay=1.2 + i/8)

sky.render(seconds=18)
