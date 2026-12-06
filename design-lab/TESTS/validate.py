"""Synthetic legacy-schema test helper, using the public validator."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'TOOLS'))
import project_io as p

def validate(data):
    try: p.validate(data)
    except p.Invalid as exc: return [str(exc)]
    return []
