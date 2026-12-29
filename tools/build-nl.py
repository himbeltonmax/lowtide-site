#!/usr/bin/env python3
"""Builds the old Dutch homepage (lowtide.eu/nl/home) from home.html (the old homepage, lowtide.eu/home).

index.html holds both languages: <span lang="nl"> / <span lang="en">. CSS shows only
the language in <html data-lang>. This script flips that to Dutch, swaps the head
texts and points relative links one folder up. Run: python3 tools/build-nl.py OUTDIR
"""
import re, sys, os

out = sys.argv[1] if len(sys.argv) > 1 else '_site'
src = open('home.html', encoding='utf-8').read()

swap = [
    ('<html lang="en" data-lang="en">', '<html lang="nl" data-lang="nl">'),
    ('Turn off algorithms with Lowtide · Less screen time', 'Zet algoritmes uit met Lowtide · Minder schermtijd'),
    ('Turn off algorithms with Lowtide. See only who you follow on Instagram and YouTube: no endless doomscrolling, suggested content, Reels or Shorts. Less screen time, more friends. For iPhone and Android.',
     'Zet algoritmes uit met Lowtide. Zie op Instagram en YouTube alleen wie je volgt: geen eindeloos doomscrollen, aanbevolen content, Reels of Shorts. Minder schermtijd, meer vrienden. Voor iPhone en Android.'),
    ('<meta property="og:locale" content="en_GB">\n<meta property="og:locale:alternate" content="nl_NL">', '<meta property="og:locale" content="nl_NL">\n<meta property="og:locale:alternate" content="en_GB">'),
    ('alt="Lowtide: social apps without algorithms"', 'alt="Lowtide: social apps zonder algoritmes"'),
    ('<meta property="og:url" content="https://lowtide.eu/">', '<meta property="og:url" content="https://lowtide.eu/nl/">'),
    ('<link rel="canonical" href="https://lowtide.eu/">', '<link rel="canonical" href="https://lowtide.eu/nl/">'),
]
for a, b in swap:
    if a not in src:
        sys.exit('build-nl: not found in home.html: ' + a)
    src = src.replace(a, b)

# Relative links/images (icon.png, filter.html, ...) live one folder up.
src = re.sub(r'((?:src|href)=")(?!https?:|#|/|\./|mailto:|data:)([^"]+")', r'\1../\2', src)

src = src.replace('<!doctype html>\n', '<!doctype html>\n<!-- GENERATED from home.html by tools/build-nl.py. Do not edit: edit home.html (span lang="nl" pairs). -->\n', 1)

os.makedirs(os.path.join(out, 'nl'), exist_ok=True)
open(os.path.join(out, 'nl', 'home.html'), 'w', encoding='utf-8').write(src)
print('built', os.path.join(out, 'nl', 'home.html'))
