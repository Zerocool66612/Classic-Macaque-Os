"""Application-first Flathub search with an explicit related-results opt-in."""
import re

ID = re.compile(r'[A-Za-z0-9_]+(?:\.[A-Za-z0-9_-]+){2,}')
EXTENSIONS = {'debug', 'locale', 'sdk', 'docs', 'doc', 'plugin', 'plugins',
              'extension', 'extensions', 'runtime', 'platform', 'sources',
              'translations', 'symbols', 'theme', 'themes', 'addon', 'addons'}

def norm(value):
    return ' '.join(re.findall(r'\w+', value.casefold().replace('_', ' ')))

def app_results(lines, query, related=False):
    """Preserve one row per application ID; favor exact title or ID-leaf matches."""
    found = {}
    for row in lines:
        fields = [v.strip() for v in row.split('\t')]
        if len(fields) < 4 or 'flathub' not in [v.strip() for v in fields[3].split(',')]:
            continue
        appid, name, desc = fields[:3]
        if not ID.fullmatch(appid):
            continue
        found.setdefault(appid, (appid, name, desc))
    q = norm(query)
    def exact(row):
        appid, name, _ = row
        return q in {norm(name), norm(appid), norm(appid.rsplit('.', 1)[-1])}
    def direct(row):
        appid, name, _ = row
        return q in norm(name) or q in norm(appid)
    def extension(row):
        appid, name, _ = row
        parts = set(re.split(r'[.\-_]', appid.casefold()))
        return bool(parts & EXTENSIONS) or bool(re.search(r'\b(?:plug[- ]?ins?|add[- ]?ons?|language packs?|debug symbols)\b', name, re.I))
    rows = list(found.values())
    if not related:
        rows = [row for row in rows if not extension(row)]
        matches = [row for row in rows if exact(row)]
        if matches:
            rows = matches
        else:
            matches = [row for row in rows if direct(row)]
            if matches:
                rows = matches
            else:
                matches = [row for row in rows if q in norm(row[2])]
                if matches:
                    rows = matches
    rows.sort(key=lambda row: (not exact(row), not direct(row), row[1].casefold(), row[0]))
    return ['\t'.join(row) for row in rows]
