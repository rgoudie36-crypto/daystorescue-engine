import os,json,sys,urllib.request,concurrent.futures as cf
K=os.environ.get('ELEVENLABS_API_KEY') or 'placeholder'
def post(path,body,out):
    if os.path.exists(out): return out+' cached'
    r=urllib.request.Request('https://api.elevenlabs.io/v1/'+path,json.dumps(body).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try: d=urllib.request.urlopen(r,timeout=100).read()
    except urllib.error.HTTPError as e: return f'{out} HTTP {e.code} {e.read()[:250]}'
    open(out,'wb').write(d); return f'{out} {len(d)}'
PILOT='SOYHLrjzK2X1ezoPC6cr'; GOLD='TX3LPaxmHKxFdv7VOQHJ'; MO='N2lVS1w4EtoT3dr4eOWO'; ARMY='pNInz6obpgDQGcFmaJgB'
L={
'21jumped':(GOLD,"[hushed, shaken] I jumped out of a plane last night."),
'22where':(GOLD,"[breath catches] I have no idea where I am."),
'23crew':(GOLD,"[voice cracking] Two of my crew jumped too."),
'24hey':(GOLD,"[shouting desperately into the distance] HEY!"),
'25nobody':(GOLD,"[whispers, afraid] Nobody knows where we are."),
'26pilot':(PILOT,"[screaming over roaring engines] Bail out! Bail out, NOW!"),
'27mo':(MO,"[in pain, dry humor] Took you long enough. [winces] My foot's broken."),
'28found':(GOLD,"[relieved, breathless laugh] Mo! You're alive!"),
}
S={
'plane':("Inside a World War Two bomber at night, four propeller engines sputtering, coughing and failing, fire roaring, metal rattling, alarm",7),
'jump':("Falling out of an aircraft, sudden violent rush of wind, plane engines fading away fast above",4),
'chute':("Parachute snapping open hard, canvas crack, harness jerk, then quiet",2.5),
'glide':("Quiet high altitude night wind, parachute canvas gently fluttering, eerie and lonely",12),
'crash':("Body scraping and bouncing along a rock wall, fabric tearing and snagging, rocks tumbling, abrupt stop",4),
'pebbles':("A few small stones falling off a cliff, long silence, then very faint distant clatter far below, huge canyon echo",6),
'dawn':("Vast desert canyon at dawn, soft wind, a faint river very far below, one canyon wren singing with long echo",14),
'flyby':("Low flying World War Two bomber passing right overhead in a canyon, echoing off walls, then a heavy bundle thuds on dirt",7),
'paper':("Hands unfolding a crinkled paper note, close up",2),
'drone':("Cinematic deep suspense drone slowly rising in tension, no melody, film score",14),
'hit':("Single deep cinematic low impact with long reverb tail, film trailer",4),
}
J=[(f'text-to-speech/{v}?output_format=mp3_44100_128',dict(text=t,model_id='eleven_v3',settings=None,voice_settings=dict(stability=0.0)),f'{k}.mp3') for k,(v,t) in L.items()]
for j in J: j[1].pop('settings')
J+=[('sound-generation',dict(text=t,duration_seconds=s,prompt_influence=0.5),f'fx_{k}.mp3') for k,(t,s) in S.items()]
print(post(*J[0])); print(post(*J[len(L)]))
with cf.ThreadPoolExecutor(3) as x:
    for r in x.map(lambda j:post(*j),J): print(r)
