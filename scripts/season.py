"""Which season the site is on. Single source: CURRENT_YEAR in script.js. Every builder imports from here.
ROOT          this checkout (a worktree or copy builds itself, never E:/Insta)
CURRENT_YEAR  the season switch (schedule, countdown, race hub)
RESULTS_YEAR  the season with results: CURRENT_YEAR once data/api/<year>/results.json has a race, last season before that
OFFLINE       F1WOW_OFFLINE=1: no network, only data/api and the cache (used by the rollover rehearsal)"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/') + '/'
CURRENT_YEAR = int(re.search(r'^const CURRENT_YEAR = (\d{4});', open(ROOT + 'script.js', encoding='utf-8').read(), re.M).group(1))
OFFLINE = os.environ.get('F1WOW_OFFLINE') == '1'


def mrdata(year, name):
    """data/api/<year>/<name>.json -> MRData, or None when the file does not exist."""
    p = f'{ROOT}data/api/{year}/{name}.json'
    return json.load(open(p, encoding='utf-8'))['MRData'] if os.path.exists(p) else None


def has_results(year):
    m = mrdata(year, 'results')
    return bool(m and m['RaceTable']['Races'])


def season_complete(year):
    """Every scheduled round of the year has a result."""
    s = f'{ROOT}data/api/{year}.json'
    if not os.path.exists(s) or not has_results(year):
        return False
    rounds = [int(r['round']) for r in json.load(open(s, encoding='utf-8'))['MRData']['RaceTable']['Races']]
    return max(int(r['round']) for r in mrdata(year, 'results')['RaceTable']['Races']) >= max(rounds)


RESULTS_YEAR = CURRENT_YEAR if has_results(CURRENT_YEAR) else CURRENT_YEAR - 1
COMPARE = f'{ROOT}data/compare-{RESULTS_YEAR}.json'
