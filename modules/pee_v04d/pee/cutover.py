"""Master-only staged V0.4A -> tactical handoff. No reverse sync or silent omissions."""
from .session_authority import SpatialSession,digest,strict_json
from .scene_next import SceneNext
from .legacy import canonical

REVIEW_FIELDS=('groups_and_actors','observations_and_secrets','vertical_connections','locks_and_barriers','environment_and_terrain','adapter_state_and_effects')

def prepare(source,*,master=False,**options):
    if master is not True:raise ValueError('solo Master')
    from .tactical_bridge import stage
    x,report=stage(source,master=True,**options)
    stage_snapshot=SceneNext.restore(x.snapshot()).snapshot()
    return {'source_sha256':digest(source),'stage_sha256':digest(stage_snapshot),'stage_snapshot':stage_snapshot,'options':options,'report':report,'review_required':list(REVIEW_FIELDS)}

def activate(source,prepared,reviewed_snapshot,review,*,master=False):
    if master is not True:raise ValueError('solo Master')
    if not isinstance(review,dict) or set(review)!=set(REVIEW_FIELDS) or any(not isinstance(v,str) or not v.strip() for v in review.values()):raise ValueError('riconciliazione incompleta')
    # Reconstruct the staged baseline independently, don't trust caller-supplied digest.
    expected=prepare(source,master=True,**prepared['options'])
    if canonical(expected)!=canonical(prepared):raise ValueError('staging o archivio modificato')
    base=SceneNext.restore(expected['stage_snapshot']);reviewed=SceneNext.restore(reviewed_snapshot)
    if canonical(base.config)!=canonical(reviewed.config) or canonical(base.events)!=canonical(reviewed.events[:len(base.events)]):raise ValueError('baseline di staging non preservata')
    return SpatialSession(reviewed.snapshot(),master=True,narrative_archive=source,reconciliation=canonical({'review':review,'source_sha256':expected['source_sha256'],'stage_sha256':expected['stage_sha256']}))
