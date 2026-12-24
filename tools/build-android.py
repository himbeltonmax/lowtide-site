#!/usr/bin/env python3
"""Builds the Android pages lowtide.eu/nl/android and lowtide.eu/en/android from index.html.

Same page as the homepage (max 12-24: "maak de websites weeer gelijk. eigenlijk zo min mogelijk
verschil android en apple maken"). Only differences: Android button first (Google Play), iPhone
second (back to the homepage), Android logo on the pill, titles/links, and the Android "how it
works" panel (same text, plus Facebook.com, which only the Android app has). Run: python3 tools/build-android.py OUTDIR
"""
import re, sys, os

out = sys.argv[1] if len(sys.argv) > 1 else '_site'
base = open('index.html', encoding='utf-8').read()
PLAY = 'https://play.google.com/store/apps/details?id=eu.lowtide.app&amp;referrer=utm_source%3Dsite%26utm_medium%3Dandroid-page'

def must(src, a, b, count=1):
    n = src.count(a)
    if n != count:
        sys.exit(f'build-android: expected {count}x, found {n}x: {a[:120]}')
    return src.replace(a, b)

def build(lang):
    s = base
    home = '/nl/' if lang == 'nl' else '/'
    other = 'en' if lang == 'nl' else 'nl'
    # head
    s = must(s, '<html lang="en" data-lang="en">', f'<html lang="{lang}" data-lang="{lang}">')
    title = 'Lowtide voor Android · Klaar met social media' if lang == 'nl' else 'Lowtide for Android · Done with social media'
    s = re.sub(r'<title>[^<]*</title>', '<title>' + title + '</title>', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">', s, count=1)
    desc = ('Lowtide voor Android filtert eindeloos doomscrollen, aanbevolen content, advertenties en AI-content uit je social apps. Zie meer vrienden in minder tijd.' if lang == 'nl'
            else 'Lowtide for Android filters endless doomscrolling, suggested content, ads and AI content out of your social apps. See more friends in less time.')
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?', '', s)
    s = must(s, '<link rel="canonical" href="https://lowtide.eu/">', f'<link rel="canonical" href="https://lowtide.eu/{lang}/android">\n<link rel="alternate" hreflang="nl" href="https://lowtide.eu/nl/android">\n<link rel="alternate" hreflang="en" href="https://lowtide.eu/en/android">')
    s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="https://lowtide.eu/{lang}/android">', s, count=1)
    # language links point to the other Android page
    s = must(s, '<a class="lc-btn" href="/nl/" data-l="nl">', '<a class="lc-btn" href="/nl/android" data-l="nl">')
    s = must(s, '<a class="lc-btn" href="/" data-l="en">', '<a class="lc-btn" href="/en/android" data-l="en">')
    s = must(s, '<a class="flag" lang="en" href="/nl/"', '<a class="flag" lang="en" href="/nl/android"')
    s = must(s, '<a class="flag" lang="nl" href="/"', '<a class="flag" lang="nl" href="/en/android"')
    # buttons: same places as the homepage: main (left) = Google Play, second = back to the iPhone page
    apple = re.search(r'<a class="st-btn" href="https://testflight[^>]*>(<svg.*?</svg>)', s, re.S).group(1)
    andr = re.search(r'<a class="st-btn st-sec" lang="nl" href="/nl/android">(<svg.*?</svg>)', s, re.S).group(1)
    main_t = 'Download op Android' if lang == 'nl' else 'Get it on Android'
    sec_t = 'Bekijk de iPhone-pagina' if lang == 'nl' else 'See the iPhone page'
    pat = re.compile(r'<a class="st-btn" href="https://testflight[^"]*"[^>]*>.*?</a><a class="st-btn st-sec" lang="nl" href="/nl/android">.*?</a><a class="st-btn st-sec" lang="en" href="/en/android">.*?</a>', re.S)
    s, n = pat.subn(lambda m: f'<a class="st-btn" href="{PLAY}" target="_blank" rel="noopener">{andr}{main_t}</a><a class="st-btn st-sec" href="{home}">{apple}{sec_t}</a>', s)
    if n != 2: sys.exit(f'build-android: buttons replaced {n}x')
    # pill above the Lowtide phone
    s, n = re.subn(r'<span class="d-lbl c dev-pill"><svg.*?</svg><span lang="nl">Met Lowtide</span><span lang="en">With Lowtide</span></span>',
                   lambda m: f'<span class="d-lbl c dev-pill">{andr}' + ('Met Lowtide' if lang == 'nl' else 'With Lowtide') + '</span>', s, count=1, flags=re.S)
    if n != 1: sys.exit('build-android: dev-pill not found')
    # how it works: only the Android panel, no tab bar
    s = must(s, 'id="p-ios" >', 'id="p-ios" hidden>')
    s = must(s, 'id="p-and"  hidden>', 'id="p-and" >')
    # relative links one folder up
    s = re.sub(r'((?:src|href)=")(?!https?:|#|/|\./|mailto:|data:)([^"]+")', r'\1../\2', s)
    s = s.replace('href="./"', f'href="{home}"')
    s = s.replace('<!doctype html>\n', '<!doctype html>\n<!-- GENERATED from index.html by tools/build-android.py. Do not edit. -->\n', 1)
    os.makedirs(os.path.join(out, lang), exist_ok=True)
    open(os.path.join(out, lang, 'android.html'), 'w', encoding='utf-8').write(s)
    print('built', os.path.join(out, lang, 'android.html'))

for l in ('nl', 'en'):
    build(l)
