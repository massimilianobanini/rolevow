"""Documentary regression tests; not an external legal or gameplay decision."""
import json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return (ROOT / path).read_text(encoding='utf-8')
class CP07ReleaseScope(unittest.TestCase):
    def test_unknown_game_cannot_bypass_known_profile(self):
        core = read('core/CORE.md')
        self.assertIn('a recognized restricted game is not an unknown game', core)
        self.assertIn('cannot bypass its profile through an alias', core)
        self.assertIn('publisher-specific boundaries remain binding', core)
    def test_mork_borg_lookup_without_new_grant(self):
        quick = read('adapters/mork-borg/QUICKSTART.md')
        self.assertIn('first check whether narrowly scoped lookup is actually permitted', quick)
        self.assertIn('without relying on the Third Party License', quick)
        self.assertIn('Do not generate product material under the Third Party License', quick)
        self.assertIn('This check is not a new grant', read('adapters/mork-borg/NOTICE.md'))
    def test_distribution_review_does_not_clear_daggerheart(self):
        notice = read('THIRD-PARTY-NOTICES.md')
        self.assertIn('do not extend or redistribute its derived material on the basis of this check alone', notice)
        self.assertIn('No finding that this GitHub/ChatGPT format is authorized', notice)
        self.assertIn('Previous modifications: Divertoscopio', notice)
    def test_all_routes_remain_experimentally_unvalidated(self):
        rows = json.loads(read('library/RULES-INDEX.json'))['profiles']
        self.assertEqual(len(rows), 77)
        self.assertTrue(all(row['english_validation'] == 'NOT_EVALUATED' for row in rows))
        self.assertEqual(next(row['entry_mode'] for row in rows if row['id']=='mork-borg'), 'assist')
        self.assertEqual(len(read('BOOTSTRAP.md').encode()), 24092)
