"""CP34 SCI structural and fail-closed regression checks; offline, not actual play.

The three derived games retain their existing inherited reference profiles rather
than becoming independent SCI catalogues. Family & Mixed Age remains an overlay.
"""
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch
from urllib.parse import parse_qsl, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from library import route_preflight as pf

DERIVED = {'avventura-pulp-esplosiva', 'passione-e-tradimenti', 'tattica-eroica'}
SETTINGS = ('eberron', 'journey-to-ragnarok')
WARHAMMER = ('wfrp4', 'dark-heresy2e', 'imperium-maledictum-2023', 'wrath-glory-2020')
ROW = re.compile(r'^\|\s*([^|]+?)\s*\|\s*(\[(?:\\\||[^|])+?\]\(https?://[^|]+\))\s*\|\s*$')
DIVIDER = re.compile(r'^\|\s*:?-+:?\s*\|\s*:?-+:?\s*\|$')
PRIVATE = re.compile(r'(?:drive|docs|sheets|slides)\.google\.com|drive\.usercontent\.google\.com|forms\.gle|/mnt/' r'data/|sandbox' r':/', re.I)


def norm(url):
    p = urlsplit(url)
    host = p.hostname.lower().removeprefix('www.')
    path = p.path.rstrip('/')
    query = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
             if not (k.startswith('utm_') or k in ('pp', 'si', 'feature', 'fbclid'))]
    if host == 'youtu.be':
        host, path, query = 'youtube.com', '/watch', query + [('v', path.strip('/'))]
    if host in ('old.reddit.com', 'new.reddit.com'):
        host = 'reddit.com'
    if host == 'reddit.com' and re.search(r'/comments/[^/]+', path):
        path = re.search(r'/comments/[^/]+', path)[0]
    return host, path, tuple(sorted(query)), p.fragment


class SCIContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index, cls.profiles = pf.registry(ROOT)
        cls.adapters = sorted(ROOT.glob('adapters/*/REFERENCES.md'))
        cls.catalogues = [p for p in cls.adapters if p.parent.name not in DERIVED]
        cls.catalogues += [ROOT / 'library/settings' / s / 'REFERENCES.md' for s in SETTINGS]

    def rows(self, p):
        rows = []
        for line in p.read_text(encoding='utf-8').splitlines():
            if not line.startswith('|') or line == '| Category | Reference |' or DIVIDER.fullmatch(line):
                continue
            m = ROW.fullmatch(line)
            self.assertIsNotNone(m, f'{p.name}: malformed row {line[:100]}')
            url = re.search(r'\]\((https?://.+)\)$', m[2])[1]
            self.assertTrue(urlsplit(url).hostname)
            rows.append((m[1], url))
        return rows

    def test_inventory_and_companions(self):
        self.assertEqual(len(self.adapters), 78)
        self.assertEqual(len(self.catalogues), 77)
        self.assertEqual(len(self.profiles), 77)
        self.assertNotIn('family-mixed-age', self.profiles)
        for p in self.adapters + self.catalogues[-2:]:
            with self.subTest(path=p.parent.name):
                for name in ('SOURCES.md', 'CULTURAL-REFERENCES.md'):
                    self.assertTrue(p.with_name(name).is_file())

    def test_two_columns_and_unique_links(self):
        for p in self.catalogues:
            with self.subTest(path=p.parent.name):
                self.assertIn('| Category | Reference |', p.read_text())
                rows = self.rows(p)
                self.assertTrue(rows)
                urls = [url for _, url in rows]
                self.assertEqual(len(urls), len(set(urls)))
                self.assertEqual(len(urls), len({norm(u) for u in urls}))

    def test_reference_gold_standards_and_migration_counts(self):
        expected = {'dh-srd20': 100, 'swade': 135, 'eberron': 127, 'journey-to-ragnarok': 79}
        self.assertEqual(sum(len(self.rows(p)) for p in self.catalogues), 7008)
        for p in self.catalogues:
            if p.parent.name in expected:
                self.assertEqual(len(self.rows(p)), expected[p.parent.name])

    def test_no_private_links(self):
        files = list(ROOT.glob('adapters/*/REFERENCES.md')) + list(ROOT.glob('adapters/*/CULTURAL-REFERENCES.md')) + list(ROOT.glob('adapters/*/SOURCES.md'))
        files += [p for s in SETTINGS for p in (ROOT / 'library/settings' / s).glob('*.md')]
        for p in files:
            with self.subTest(path=str(p.relative_to(ROOT))):
                self.assertIsNone(PRIVATE.search(p.read_text()))

    def test_reference_contract_and_no_preload(self):
        for p in self.catalogues:
            with self.subTest(path=p.parent.name):
                t = p.read_text()
                for phrase in ('explicit deep reading or a relevant dispute', 'never load automatically', 'Community guidance is not RAW' if p.parent.parent.name == 'adapters' else 'not RAW authority'):
                    self.assertIn(phrase, t)
        m = json.loads((ROOT / 'library/RUNTIME-MANIFEST.json').read_text())
        paths = m['pre_gate'] + m['post_gate_order'] + m['fast_live_narrative'] + list(m['sha256']) + list(m['git_blobs'])
        self.assertFalse(any('REFERENCES.md' in p or p.startswith('library/settings/') for p in paths))
        # RoleVow also hashes optional documents for offline QA. Hash membership
        # is not runtime loading; protect both the actual load order and the text.
        self.assertNotIn('library/GENRE-CRAFT.md', m['pre_gate'] + m['post_gate_order'] + m['fast_live_narrative'])
        genre = (ROOT / 'library/GENRE-CRAFT.md').read_bytes()
        self.assertEqual(pf.sha(genre), m['sha256']['library/GENRE-CRAFT.md'])
        self.assertEqual(pf.blob(genre), m['git_blobs']['library/GENRE-CRAFT.md'])
        for phrase in (b'not an adapter', b'after the gate only', b'No automatic loading'):
            self.assertIn(phrase, genre)
        self.assertEqual(m['pre_gate'], ['BOOTSTRAP.md'])
        self.assertEqual(m['fast_live_narrative'], ['BOOTSTRAP.md'])

    def test_scope_and_family(self):
        for edition in ('5e-srd51', '5e-srd521'):
            t = (ROOT / 'adapters' / edition / 'REFERENCES.md').read_text()
            self.assertIn('minimal edition-specific bibliography', t)
            self.assertIn('selected setting, tone, risk, or theme', t)
        for game in WARHAMMER:
            self.assertIn('Part of the Warhammer family SCI', (ROOT / 'adapters' / game / 'REFERENCES.md').read_text())
        self.assertIn('cross-system overlay, not a standalone game', (ROOT / 'adapters/family-mixed-age/REFERENCES.md').read_text())

    def test_optional_lookup_all_profiles_both_triggers(self):
        for k, r in self.profiles.items():
            for trigger in ('deep_dive', 'claim'):
                with self.subTest(profile=k, trigger=trigger):
                    result = pf.lookup_bibliography(k, trigger=trigger, expected_edition=r['edition'], gate_passed=True, scope_confirmed=True, root=ROOT)
                    self.assertEqual(result['status'], 'FOUND')
                    self.assertFalse(result['content_returned'])
                    self.assertFalse(result['external_access'])
                    self.assertEqual(result['bibliography'], r['bibliography'])

    def test_lookup_rejects_before_io(self):
        args = dict(expected_edition=self.profiles['dnd_2014']['edition'], root=ROOT)
        with patch.object(pf, 'read', side_effect=AssertionError('unexpected file read')):
            for trigger, gate, scope in [('ordinary',True,True), ('boot',True,True), ('deep_dive',False,True), ('claim',True,False)]:
                with self.subTest(trigger=trigger, gate=gate, scope=scope), self.assertRaises(ValueError):
                    pf.lookup_bibliography('dnd_2014', trigger=trigger, gate_passed=gate, scope_confirmed=scope, **args)

    def test_edition_mismatch_and_tampered_bibliography(self):
        r = self.profiles['dnd_2014']
        args = dict(trigger='deep_dive', gate_passed=True, scope_confirmed=True, root=ROOT)
        with self.assertRaisesRegex(ValueError, 'Edition mismatch'):
            pf.lookup_bibliography('dnd_2014', expected_edition=self.profiles['dnd_2024']['edition'], **args)
        real_read = pf.read
        def tampered(root, path, cap=2_000_000):
            data = real_read(root, path, cap)
            return data + b'\nunauthorized alteration' if path == r['bibliography']['path'] else data
        with patch.object(pf, 'read', side_effect=tampered), self.assertRaisesRegex(ValueError, 'Bibliography mismatch'):
            pf.lookup_bibliography('dnd_2014', expected_edition=r['edition'], **args)

    def test_normal_routes_never_read_bibliographies(self):
        real_read = pf.read
        def guarded(root, path, cap=2_000_000):
            if 'REFERENCES.md' in path:
                raise AssertionError(f'Unexpected bibliography read: {path}')
            return real_read(root, path, cap)
        with patch.object(pf, 'read', side_effect=guarded):
            for k, r in self.profiles.items():
                with self.subTest(profile=k):
                    opts = dict(variant=pf.VARIANTS[k][0]) if k in pf.VARIANTS else {}
                    if k == 'mythic-gme-2e': opts['host_profile'] = 'dnd_2014'
                    result = pf.check_route(k, edition=r['edition'], requested_mode='assist', gate_passed=True, scope_confirmed=True, conditions_confirmed=True, noncommercial_confirmed=True, root=ROOT, **opts)
                    self.assertEqual(result['status'], 'CONSISTENT')

    def test_setting_gate_and_no_edition_conversion(self):
        args = dict(gate_passed=True, scope_confirmed=True, root=ROOT)
        for setting, profile, version in [('eberron','dnd_2014','2014'), ('eberron','dnd_2024','2024'), ('journey-to-ragnarok','dnd_2014','core-2018'), ('journey-to-ragnarok','dnd_2014','quickstart-it-2017')]:
            for intent in ('play','prepare','reference','ordinary'):
                r = pf.review_setting(setting, profile=profile, version=version, edition=self.profiles[profile]['edition'], intent=intent, **args)
                self.assertEqual(r['status'], 'FOUND' if intent in ('play','prepare') else 'NO_LOAD')
                self.assertFalse(r['applied']); self.assertFalse(r['route_selected'])
        r = pf.review_setting('journey-to-ragnarok', profile='dnd_2024', version='2024', edition=self.profiles['dnd_2024']['edition'], intent='play', **args)
        self.assertEqual(r['reason'], 'base')

    def test_mla_and_adapter_contract_text(self):
        checks = {
            'adapters/swade/SOURCES.md': ('do not request uploads, extracts, summaries or AI processing', 'including for private use'),
            'adapters/ars-magica-5e-standard/ADAPTER.md': ('interrupted seasonal project', 'keep their authority and knowledge separate'),
            'adapters/cryptid-creeks-2024/ADAPTER.md': ('do not treat the next question as unlocked', 'does not rewrite observations'),
            'adapters/everyone-is-john-2002/ADAPTER.md': ('outside the shared chat', 'do not promise secrecy'),
            'adapters/end-of-the-world-ffg/ADAPTER.md': ('from memory or external sources', 'Consent can be withdrawn'),
            'adapters/dread-tower/SCENE-DIRECTION.md': ('No arbitrary return of the character', 'no retroactive reversal'),
        }
        for path, phrases in checks.items():
            for phrase in phrases:
                self.assertIn(phrase, (ROOT / path).read_text())


if __name__ == '__main__':
    unittest.main()
