"""One shared SVG projection for normal maps, spell areas and threat overlays."""
from .fog_renderer import draw


def render(v,preview,options):
    return draw(v,options,preview=preview,show_effects=True)
