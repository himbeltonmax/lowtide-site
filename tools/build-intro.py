#!/usr/bin/env python3
"""Makes the intro (intro.html) the homepage. Run after build-nl.py: python3 tools/build-intro.py OUTDIR

intro.html holds both languages (<span lang="nl"> / <span lang="en">, CSS shows the one in <html data-lang>).
- OUTDIR/index.html    = intro in English  (lowtide.eu/)
- OUTDIR/nl/index.html = intro in Dutch    (lowtide.eu/nl/)
- the old homepage stays at OUTDIR/home.html (EN) and OUTDIR/nl/home.html (NL), to switch back:
  remove this script from the deploy workflow.
"""
import os, sys
out = sys.argv[1] if len(sys.argv) > 1 else '_site'
os.replace(os.path.join(out, 'index.html'), os.path.join(out, 'home.html'))
os.replace(os.path.join(out, 'nl', 'index.html'), os.path.join(out, 'nl', 'home.html'))
src = open('intro.html', encoding='utf-8').read()
def need(a, s):
    if a not in s: sys.exit('build-intro: not found in intro.html: ' + a)
for a in ['<html lang="nl" data-lang="nl">', '<meta name="robots" content="noindex, nofollow">\n', '<title>Lowtide · Wat als social media weer een einde had?</title>']: need(a, src)
DESC_EN = 'Turn off algorithms with Lowtide. See only who you follow on Instagram and YouTube: no endless doomscrolling, suggested content, Reels or Shorts. Less screen time, more friends. For iPhone and Android.'
DESC_NL = 'Zet algoritmes uit met Lowtide. Zie op Instagram en YouTube alleen wie je volgt: geen eindeloos doomscrollen, aanbevolen content, Reels of Shorts. Minder schermtijd, meer vrienden. Voor iPhone en Android.'
alt = '<link rel="alternate" hreflang="en" href="https://lowtide.eu/">\n<link rel="alternate" hreflang="nl" href="https://lowtide.eu/nl/">\n<link rel="alternate" hreflang="x-default" href="https://lowtide.eu/">\n'
def page(lang):
    s = src.replace('<html lang="nl" data-lang="nl">', '<html lang="%s" data-lang="%s">' % (lang, lang))
    url = 'https://lowtide.eu/' if lang == 'en' else 'https://lowtide.eu/nl/'
    title = 'Turn off algorithms with Lowtide · Less screen time' if lang == 'en' else 'Zet algoritmes uit met Lowtide · Minder schermtijd'
    desc = DESC_EN if lang == 'en' else DESC_NL
    head = ('<base href="/">\n' if lang == 'nl' else '') + '<meta name="description" content="%s">\n<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n<meta property="og:image" content="https://lowtide.eu/icon.png">\n<meta property="og:url" content="%s">\n<meta property="og:type" content="website">\n<link rel="canonical" href="%s">\n' % (desc, title, desc, url, url) + alt
    s = s.replace('<meta name="robots" content="noindex, nofollow">\n', head)
    s = s.replace('<title>Lowtide · Wat als social media weer een einde had?</title>', '<title>%s</title>' % title)
    return s.replace('<!doctype html>\n', '<!doctype html>\n<!-- GENERATED from intro.html by tools/build-intro.py. Edit intro.html. -->\n', 1)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page('en'))
open(os.path.join(out, 'nl', 'index.html'), 'w', encoding='utf-8').write(page('nl'))
print('built intro as homepage (en + nl), old homepage at home.html / nl/home.html')
