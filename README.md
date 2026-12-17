# Deny Everything: The Cat on the Keyboard

[![make.fun bounty](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/maelaozera/deny-everything-cat-keyboard/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/maelaozera/deny-everything-cat-keyboard/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

A one-frame visual gag: a big orange cat sits on a keyboard, caught
mid-crime. One paw is still planted on a glowing key, the other is
raised in denial, huge innocent eyes stare at the viewer under a
crooked halo, and the monitor behind it glows with the gibberish it
just typed — plus one suspiciously clear line: IT WAS THE DOG!

## How it works

`main.py` uses only the Python standard library. It draws the scene
with hand-written shape primitives (ellipses, polygons, capsules,
rings) and a tiny 5x7 bitmap font for the screen text, renders at
2x, downscales for anti-aliased edges, and writes a 1024x1024 PNG
with a hand-written PNG encoder to `/output/entry.png`.

Run it with:

    python3 main.py
