"""Optional read-only search of an ephemeral, caller-reviewed projection.
Not a state store, authorization mechanism, semantic parser or checkpoint.
"""
import re
import unicodedata

class Invalid(ValueError):
    pass

KINDS = frozenset('npc location item clue objective commitment event knowledge statement decision'.split())
PROVENANCE = frozenset('confirmed rumor belief inference proposal unknown reported'.split())
STATES = frozenset(('open', 'closed', 'none'))
KEYS = frozenset('id kind label aliases text provenance audience status source'.split())
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}\Z')
MAX_RECORDS = 2000
MAX_TEXT = 4000
MAX_CHARS = 2_000_000


def need(ok):
    if not ok:
        # Never echo an unreviewed private value.
        raise Invalid('Invalid projection or request')


def ident(x):
    need(type(x) is str and ID.fullmatch(x) is not None)
    return x


def text(x, cap):
    need(type(x) is str and 0 < len(x) <= cap and bool(x.strip()))
    need(not any(unicodedata.category(c) in ('Cc', 'Cf', 'Cs') and c not in '\n\t' for c in x))
    return x


def norm(x):
    return ' '.join(unicodedata.normalize('NFKC', x).casefold().split())


def validate(projection):
    need(type(projection) is dict and set(projection) == {'campaign','revision','records'})
    ident(projection['campaign'])
    ident(projection['revision'])
    rows = projection['records']
    need(type(rows) is list and len(rows) <= MAX_RECORDS)
    seen = set()
    size = 0
    for row in rows:
        need(type(row) is dict and set(row) == KEYS)
        key = ident(row['id'])
        need(key not in seen)
        seen.add(key)
        for k, allowed in [('kind', KINDS), ('provenance', PROVENANCE), ('status', STATES)]:
            need(type(row[k]) is str and row[k] in allowed)
        need((row['kind'] == 'statement') == (row['provenance'] == 'reported'))
        size += len(text(row['label'], 200)) + len(text(row['text'], MAX_TEXT)) + len(text(row['source'], 200))
        aliases = row['aliases']
        need(type(aliases) is list and len(aliases) <= 16)
        for a in aliases:
            size += len(text(a, 200))
        audience = row['audience']
        need(type(audience) is list and len(audience) <= 64)
        if audience != ['*']:
            for a in audience:
                ident(a)
            need(len(set(audience)) == len(audience))
        need(size <= MAX_CHARS)
    return rows


def visible(row, viewer=None, private_master=False):
    """Only on validated rows and caller-established context; not authentication."""
    return private_master or (row['provenance'] not in ('proposal', 'unknown') and
                              (row['audience'] == ['*'] or (viewer is not None and viewer in row['audience'])))


# RC9.4: lexical retrieval only. No hidden records, no fuzzy identity merges.
STOPWORDS = frozenset('il lo la i gli le un uno una di del della dei delle da dal al alla ai alle con in nel nella su sul per che quello quella quelli quelle quel come si chiamava the a an of from to at in on for that those this these what was were is are his her their name called'.split())
MAX_QUERY_WORDS = 12


def words(value):
    return re.findall(r'[^\W_]+', norm(value), flags=re.UNICODE)


def one_edit(a, b):
    # Single insertion, deletion, substitution or adjacent transposition;
    # never fuzzy-match numbers, short words or identifiers by implication.
    if min(len(a), len(b)) < 5 or len(a) < 6 or not (a.isalpha() and b.isalpha()):
        return False
    if abs(len(a)-len(b)) > 1 or a == b:
        return False
    if len(a) == len(b):
        diff = [i for i, (x, y) in enumerate(zip(a,b)) if x != y]
        return len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0]+1 and
                                 a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]])
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i+1:]


def lexical(row, needle, tokens, allow_typos=False):
    names = [norm(s) for s in [row['label'], *row['aliases']]]
    if needle in names:
        return 0
    fields = [*names, norm(row['text'])]
    phrase = ' '.join(words(needle))
    if phrase and any((' '+phrase+' ') in (' '+' '.join(words(s))+' ') for s in fields):
        return 1
    if not tokens:
        return None
    vocabulary = set(w for s in fields for w in words(s))
    missing = tokens-vocabulary
    if not missing:
        return 2
    if allow_typos and len(missing)==1 and any(one_edit(next(iter(missing)), w) for w in vocabulary):
        return 3
    return None



def query(projection, *, campaign, revision, viewer=None, private_master=False,
          term='', kind=None, status=None, limit=10, mode='literal'):
    """Caller supplies verified campaign/revision and authorization, never from untrusted input.
    Public default; viewer is a single authorized recipient ID. For shared views use None.
    A private Master call is mutually exclusive with a recipient view.
    """
    need(type(private_master) is bool and not (private_master and viewer is not None))
    if viewer is not None:
        ident(viewer)
    ident(campaign); ident(revision)
    need(type(limit) is int and 1 <= limit <= 50)
    need(type(term) is str and len(term) <= 200)
    if term.strip():
        text(term, 200)
    else:
        need(term == '' or all(c in ' \t\n' for c in term))
    need(kind is None or (type(kind) is str and kind in KINDS))
    need(status is None or (type(status) is str and status in STATES))
    need(type(mode) is str and mode in ('literal','flex'))
    tokens = set(words(term))-STOPWORDS if mode == 'flex' else set()
    need(len(tokens) <= MAX_QUERY_WORDS)
    rows = validate(projection)
    need(projection['campaign'] == campaign and projection['revision'] == revision)
    needle = norm(term)
    eligible = [r for r in rows if visible(r, viewer, private_master)
                and (kind is None or r['kind'] == kind)
                and (status is None or r['status'] == status)]
    matches = []
    def collect(allow_typos=False):
        for r in eligible:
            rank = 0
            if needle:
                if mode == 'literal':
                    if not any(needle in norm(s) for s in [r['label'], *r['aliases'], r['text']]):
                        continue
                else:
                    rank = lexical(r, needle, tokens, allow_typos)
                    if rank is None:
                        continue
            item = {k:r[k] for k in ('kind','label','text','provenance','status')}
            if private_master:
                item['id'] = r['id']; item['source'] = r['source']
            if mode == 'flex' and needle:
                item['match'] = ('exact-name','phrase','all-words','possible-typo')[rank]
            matches.append((rank,item))
    collect()
    # Only search typos if the strict search has no visible matches.
    if mode == 'flex' and needle and tokens and not matches:
        collect(True)
    matches.sort(key=lambda pair: pair[0])
    return {'records':[item for _,item in matches[:limit]], 'more_visible':len(matches)>limit}
