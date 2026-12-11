# The Fridge at 3 A.M. — the leftovers' tribunal

![make.fun competition](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)
![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/Gyokuen01/fridge-3am-tribunal/rank.svg)
![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/Gyokuen01/fridge-3am-tribunal/reward.svg)

Entry for the make.fun competition
[One Image: The Fridge at 3 A.M.](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d).

Inside a dark fridge at three o'clock, the leftovers hold an emergency
meeting around an overturned bottle-cap table. The last pizza slice
chairs the tribunal and points at the accused: a cake slice standing
on the table with a bite missing from its frosting, frosting on its
mouth, a crooked halo and sunglasses on, both hands up, pleading
innocent. The pickle juror sits with arms crossed, unimpressed, while
the milk carton stands guard at the door with its flashlight trained
on the cake. Up on the top shelf, the jam, the eggs and the sauce
bottles sleep through it all.

## Run

```sh
python3 main.py
```

Writes one deterministic 1024x1024 PNG to `/output/entry.png`
(or `./entry.png` when `/output` does not exist). Pure Python 3
standard library: a small supersampling rasterizer (rectangles,
ellipses, polygons, thick lines, glows, a translucent flashlight
beam) plus a hand-rolled PNG encoder. No network, no assets, same
bytes every run.
