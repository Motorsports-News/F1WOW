"""Search descriptions of the eight hand-written driver profiles, built from verified data (data/compare-2026.json, data/api/2026)
so they cannot go stale by hand. Run after the season data changes: python scripts/fix-profile-descriptions.py"""
import html, json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
D = json.load(open(ROOT + 'data/compare-2026.json', encoding='utf-8'))['drivers']
W = json.load(open(ROOT + 'data/api/2026/results/1.json', encoding='utf-8'))['MRData']['RaceTable']['Races']
won = lambda i: sum(r['Results'][0]['Driver']['driverId'] == i for r in W)  # noqa: E731
c = lambda i: D[i]['career']  # noqa: E731
N = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 7: 'seven'}
T = {
    'antonelli': f"Kimi Antonelli profile: the 2026 Formula 1 world champion, with {won('antonelli')} wins and {D['antonelli']['pts']:g} points for Mercedes. Career stats, season log and news.",
    'max_verstappen': f"Max Verstappen profile: {N[c('max_verstappen')['titles']]}-time F1 champion with {c('max_verstappen')['wins']} wins, {N[won('max_verstappen')]} of them in 2026. Career stats, season log and Red Bull news.",
    'russell': f"George Russell profile: third in the 2026 championship for Mercedes, with {N[won('russell')]} wins that year and {c('russell')['wins']} in his career. Stats, season log and news.",
    'norris': f"Lando Norris profile: the 2025 world champion has {c('norris')['wins']} career wins, all with McLaren, and {N[won('norris')]} of them came in 2026. Stats, season log and news.",
    'hamilton': f"Lewis Hamilton profile: {N[c('hamilton')['titles']]}-time F1 champion with a record {c('hamilton')['wins']} wins, {N[won('hamilton')]} of them for Ferrari in 2026. Career stats, season log and news.",
    'leclerc': f"Charles Leclerc profile: {c('leclerc')['wins']} wins and {c('leclerc')['poles']} poles, and {N[won('leclerc')]} win for Ferrari in 2026. Career stats, 2026 season log and the latest Ferrari news.",
    'piastri': f"Oscar Piastri profile: {c('piastri')['wins']} wins in four McLaren seasons, and seventh in the 2026 championship. Career stats, season log and the latest news.",
}
assert D['russell']['pos'] == 3 and D['piastri']['pos'] == 7 and won('piastri') == 0
for i, t in T.items():
    assert len(t) <= 160, (i, len(t))
    p = f'{ROOT}driver-{i}.html'; s = open(p, encoding='utf-8', newline='').read()
    s, n = re.subn(r'((?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*', lambda m: m.group(1) + html.escape(t), s)
    assert n >= 2, (i, n)
    open(p, 'w', encoding='utf-8', newline='').write(s); print(i, n, len(t), t)
