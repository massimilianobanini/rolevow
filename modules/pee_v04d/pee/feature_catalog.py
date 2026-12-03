"""Original, extensible environmental vocabulary. No copied RPG tables or mandatory mechanics."""
CATALOG={
 'architettura':('porta','portone','finestra','arco','colonna','muro','feritoia','balcone','tetto','torre','soppalco','galleria','pozzo','botola','nicchia','contrafforte','ascensore','saracinesca','grata','scala','scalinata','scala_a_pioli','rampa','ponte','passerella','ponte_levatoio','terrazza','cupola','terrapieno','fossato','crepaccio'),
 'natura':('fiume','ruscello','cascata','lago','pozza','lava','geyser','stalattite','stalagmite','radici','albero','roccia','caverna','ghiaccio','sabbia','fango','cunicolo','condotto','frana','vegetazione','cristalli','sorgente','abisso','isola'),
 'arredi':('altare','statua','tavolo','scaffale','scrigno','cassa','barile','letto','fontana','braciere','torcia','lampada','macchinario','argano','catena','corda','leva','ruota','ingranaggio','puleggia','carrello','binario','mosaico','iscrizione','tappeto','tenda','barricata','gabbia','reliquiario','oggetto_sospeso'),
 'pericoli':('trappola','precipizio','pavimento_instabile','vapore','fumo','gas','fuoco','corrente','acqua_profonda','spuntoni','macerie','sabbie_mobili','campo_magico','zona_allagata'),
 'entita':('creatura','creatura_volante','sciame','veicolo','imbarcazione','costrutto','entita_sospesa'),
 'segreti':('porta_segreta','passaggio_nascosto','botola_segreta','scomparto_segreto','parete_falsa')}
KINDS={v:k for k,vs in CATALOG.items() for v in vs}
SECRET=set(CATALOG['segreti'])
# Suggested scene motifs, not automatic generation of traversable geometry.
MOTIFS=(
 ('mulino ipogeo','fiume','ruota','passerella','controllare il flusso'),
 ('archivio a ballatoi','soppalco','scaffale','scala_a_pioli','recuperare un documento'),
 ('fortezza a terrazze','torre','feritoia','ponte_levatoio','aggirare una pattuglia'),
 ('caverna termale','vapore','sorgente','terrazza','scegliere un riparo'),
 ('fonderia abbandonata','lava','argano','binario','riattivare un meccanismo'),
 ('santuario allagato','altare','isola','imbarcazione','raggiungere un punto sacro'),
 ('galleria di vento','crepaccio','corda','balcone','attraversare un dislivello'),
 ('serra sotterranea','radici','cascata','grata','proteggere un organismo'),
 ('osservatorio in rovina','cupola','ingranaggio','scala','ricostruire un allineamento'),
 ('mercato scavato nella roccia','nicchia','tenda','rampa','negoziare un passaggio'),
 ('cisterne comunicanti','condotto','leva','scalinata','regolare il livello dell’acqua'),
 ('miniera di cristalli','cristalli','carrello','ponte','scegliere un carico'),
 ('teatro di macchina','botola','puleggia','oggetto_sospeso','cambiare una configurazione'),
 ('torre franata','frana','contrafforte','tetto','trovare un accesso alternativo'),
 ('ponte di ghiaccio','ghiaccio','fiume','roccia','valutare il percorso'),
 ('officina di chiuse','portone','corrente','ruota','aprire una via controllata'))
