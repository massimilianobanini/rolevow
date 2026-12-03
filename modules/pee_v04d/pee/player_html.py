"""Offline optional player viewer; reads only the authorised projection.
No network, no automatic game action, no storage or live synchronization.
"""
from html import escape
import json
from .fog_renderer import draw
from .grid_profiles import center
from .ux_view import known_floors, preferred_floor, visible_revision, scale_label, actor_number


def _text(value):
    return escape(str(value), quote=True)


def _status(value):
    return {'owned':'tu / controllato','memory':'ultima posizione ricordata',
            'visible_at_last_observation':'visibile all’ultima osservazione'}.get(value,'osservazione nota')


def _rows(items):
    return ''.join('<tr>'+''.join(f'<td>{_text(v)}</td>' for v in row)+'</tr>' for row in items)


def render(view, a):
    floors=known_floors(view)
    if not floors:
        raise ValueError('nessuna osservazione')
    preferred=a.get('floor',preferred_floor(view))
    if preferred not in floors:
        preferred=preferred_floor(view)
    sections=[]
    for floor in floors:
        options={'floor':floor,'cell_px':a.get('cell_px',36)}
        if floor==preferred and 'focus' in a:
            options.update(focus=a['focus'],radius_cells=a.get('radius_cells',5))
        sections.append(f'<section data-floor="{floor}"'+(' hidden' if floor!=preferred else '')+'>'+draw(view,options)+'</section>')
    floor_options=''.join(f'<option value="{f}"'+(' selected' if f==preferred else '')+f'>Piano {f}</option>' for f in floors)
    cells=[]
    for c in view['cells']:
        x,y=center(view['grid'],c['at']);cells.append({'at':c['at'],'x':x,'y':y,'z':c['z']/1000,'label':c.get('label','terreno'),'visibility':_status(c['visibility'])})
    # Escape script delimiters even though this payload contains only validated coordinates.
    payload=json.dumps(cells,ensure_ascii=True,allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    actors_payload=json.dumps([{'n':n,'label':t.get('label','Segnalino'),'at':t['at'],'z':t['z']/1000,'owned':t['visibility']=='owned','visibility':_status(t['visibility'])} for n,t in actor_number(view)],ensure_ascii=True,allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    actor_rows=_rows((n,t.get('label','Segnalino'),', '.join(map(str,t['at'])),f"{t['z']/1000:+g} m",_status(t['visibility'])) for n,t in actor_number(view))
    wall_rows=_rows((w.get('label','barriera'),', '.join(map(str,w['a'])),'aperta' if w['open'] else 'chiusa / piena',f"{w['low']/1000:+g} → {w['high']/1000:+g} m") for w in view.get('walls',[]))
    cell_rows=_rows((', '.join(map(str,c['at'])),c.get('label','terreno'),f"{c['z']/1000:+g} m",_status(c['visibility']),{'bright':'intensa','dim':'penombra','darkvision':'visione al buio'}.get(c.get('illumination'),'non precisata')) for c in view['cells'])
    from .viewer_controls import CSS, PANEL, SCRIPT
    return '''<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Mappa del giocatore</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{font:16px/1.5 system-ui;background:#18212c;color:#fff;margin:12px;max-width:1000px}h1{font-size:1.5rem;margin:.5rem 0}h2{font-size:1.1rem}button,select{font:inherit;padding:9px;margin:3px;max-width:100%;min-height:44px}button:focus-visible,select:focus-visible,textarea:focus-visible,summary:focus-visible{outline:3px solid #facc15;outline-offset:3px}#vp{overflow:auto;max-height:65vh;border:1px solid #64748b}#map{width:100%;min-width:280px}svg{display:block;width:100%;height:auto}p{font-size:.92em}textarea{width:100%;min-height:80px;font:inherit}.controls{display:flex;align-items:center;flex-wrap:wrap;gap:4px}#map.no-grid .grid-cell{stroke:none}#map.no-grid .grid-cell:hover{stroke:none}.scroll{overflow:auto}table{border-collapse:collapse;min-width:100%;text-align:left}th,td{padding:7px;border-bottom:1px solid #64748b;vertical-align:top}summary{cursor:pointer;padding:8px 0}.note{color:#d1d5db}.legend{display:flex;flex-wrap:wrap;gap:12px}details{margin-top:12px}#floor-label{font-weight:bold}@media(max-width:480px){body{margin:8px}#vp{max-height:55vh}button,select{padding:7px}}
'''+CSS+'''</style></head><body><main><h1>Mappa del giocatore</h1><p class="note">Ultima mappa delle zone che conosci · revisione visibile '''+visible_revision(view)+''' · '''+_text(scale_label(view))+'''. Questa è una mappa salvata. Non si aggiorna da sola. Se la situazione cambia, chiedi una nuova mappa in chat. Quello che fai qui non cambia la partita.</p><div class="controls"><label>Piano <select id="floor">'''+floor_options+'''</select></label><button id="minus" type="button" aria-label="Riduci zoom">−</button><button id="plus" type="button" aria-label="Aumenta zoom">+</button><button id="reset" type="button">Ripristina zoom</button><button id="center" type="button">Centra sul mio personaggio</button><button id="grid" type="button" aria-pressed="false">Nascondi griglia</button></div>'''+PANEL+'''<p id="status" role="status" aria-live="polite">Questa mappa non invia azioni al Master.</p><div id="vp" tabindex="0" aria-label="Mappa scorrevole"><div id="map">'''+''.join(sections)+'''</div></div><p class="legend"><span>● Cerchio: controllato</span><span>◆ Rombo: osservato</span><span>□ Quadrato: ricordato</span><span>Tratteggio: zona ricordata o passaggio noto</span><span>×N: più segnalini sovrapposti (vedi tabella)</span><span>Contorno: ingombro osservato</span></p><details open><summary>Segnalini conosciuti</summary><div class="scroll"><table><thead><tr><th>N.</th><th>Nome</th><th>Coordinate</th><th>Quota</th><th>Cosa sai</th></tr></thead><tbody>'''+actor_rows+'''</tbody></table></div></details><details><summary>Muri e ostacoli conosciuti</summary><div class="scroll"><table><thead><tr><th>Elemento</th><th>Cella</th><th>Stato</th><th>Quote</th></tr></thead><tbody>'''+wall_rows+'''</tbody></table></div></details><details><summary>Elenco delle zone conosciute</summary><div class="scroll"><table><thead><tr><th>Coordinate</th><th>Terreno</th><th>Quota</th><th>Cosa sai</th><th>Luce</th></tr></thead><tbody>'''+cell_rows+'''</tbody></table></div></details><h2>Misura la distanza scegliendo due punti</h2><label>Da <select id="from"></select></label><label>A <select id="to"></select></label><p id="measurement" aria-live="polite"></p><h2>Note temporanee</h2><textarea aria-label="Note personali non salvate" placeholder="Appunti locali: non vengono salvati né inviati al Master."></textarea></main><script type="application/json" id="known">'''+payload+'''</script><script type="application/json" id="known-actors">'''+actors_payload+'''</script><script>
"use strict";let z=100;const by=id=>document.getElementById(id);const m=by("map");const vp=by("vp");const status=t=>by("status").textContent=t;
function show(){m.style.width=z+"%";status("Zoom "+z+"%. Vista locale.");}by("plus").onclick=()=>{z=Math.min(400,z+25);show()};by("minus").onclick=()=>{z=Math.max(50,z-25);show()};by("reset").onclick=()=>{z=100;show()};
function floor(){document.querySelectorAll("section[data-floor]").forEach(s=>s.hidden=s.dataset.floor!==by("floor").value);vp.scrollTop=0;vp.scrollLeft=0;status("Piano "+by("floor").value+"; ultima osservazione.");}by("floor").onchange=floor;
by("grid").onclick=()=>{let on=m.classList.toggle("no-grid");by("grid").setAttribute("aria-pressed",String(on));by("grid").textContent=on?"Mostra griglia":"Nascondi griglia";};
by("center").onclick=()=>{let token=m.querySelector("section:not([hidden]) .owned-token");if(!token){let section=Array.from(m.querySelectorAll("section[data-floor]")).find(s=>s.querySelector(".owned-token"));if(section){by("floor").value=section.dataset.floor;floor();token=section.querySelector(".owned-token");}}if(!token){status("Il tuo personaggio non è presente in questa mappa.");return;}let r=token.getBoundingClientRect(),v=vp.getBoundingClientRect();vp.scrollLeft+=r.left+r.width/2-v.left-v.width/2;vp.scrollTop+=r.top+r.height/2-v.top-v.height/2;status("Mappa centrata sul tuo personaggio.");};
const known=JSON.parse(by("known").textContent);for(const id of ["from","to"]){known.forEach((v,i)=>{const o=document.createElement("option");o.value=i;o.textContent=v.at.join(", ")+" · "+v.z+" m";by(id).appendChild(o)});by(id).onchange=measure;}function measure(){let a=known[Number(by("from").value)],b=known[Number(by("to").value)];let n=Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);by("measurement").textContent=n.toLocaleString("it-IT",{maximumFractionDigits:3})+" m / "+(n/0.3048).toLocaleString("it-IT",{maximumFractionDigits:3})+" ft (distanza in linea retta; non dice quanti passi puoi fare)";}measure();
'''+SCRIPT+'''
</script></body></html>'''
