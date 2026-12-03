"""PEE: legacy API remains independent of optional features."""
from .legacy import Dungeon, canonical, render_svg

def __getattr__(name):
    if name == 'Engine':
        from .engine import Engine
        return Engine
    if name == 'PlayerEngine':
        from .player_engine import PlayerEngine
        return PlayerEngine
    if name == 'AltitudeEngine':
        from .altitude_engine import AltitudeEngine
        return AltitudeEngine
    if name == 'TacticalScene':
        from .tactical_scene import TacticalScene
        return TacticalScene
    if name == 'SceneNext':
        from .scene_next import SceneNext
        return SceneNext
    if name == 'SpatialSession':
        from .session_authority import SpatialSession
        return SpatialSession
    if name == 'SceneCombat':
        from .scene_combat import SceneCombat
        return SceneCombat
    if name == 'CombatSession':
        from .combat_session import CombatSession
        return CombatSession
    raise AttributeError(name)

# Optional V0.3 is imported by name only, not by the V0.1/V0.2 APIs.
