"""Intentional feature exclusion; keep numerical spatial functions and website."""
import ast
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'modules/pee_v04d/pee'
REMOVED={'altitude_renderer','effect_renderer','environment_symbols','fog_renderer','player_html','player_renderer','renderer','viewer_controls'}
class NoRenderers(unittest.TestCase):
    def test_renderers_removed(self):
        for name in REMOVED:
            self.assertFalse((PACKAGE/(name+'.py')).exists())
        for p in PACKAGE.glob('*.py'):
            tree=ast.parse(p.read_text(encoding='utf-8'))
            for n in ast.walk(tree):
                if isinstance(n,ast.ImportFrom):
                    self.assertNotIn(n.module,REMOVED,p.name)
                if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='load' and n.args and isinstance(n.args[0],ast.Constant):
                    self.assertNotIn(n.args[0].value,REMOVED,p.name)
                if isinstance(n,ast.FunctionDef):
                    self.assertNotEqual(n.name,'render_svg',p.name)
            self.assertNotIn('<svg',p.read_text(encoding='utf-8').lower(),p.name)
        self.assertNotIn('def render_svg',(ROOT/'modules/pee/pee.py').read_text())
    def test_numerical_geometry_remains(self):
        for name in ('grid_profiles','combat_geometry','creature_cover','effect_shapes','vision3d','tactical_movement','scene_combat','combat_session','neutral_export'):
            self.assertTrue((PACKAGE/(name+'.py')).is_file())
        self.assertTrue((ROOT/'index.html').is_file())
        self.assertFalse((ROOT/'modules/graphics3d').exists())
