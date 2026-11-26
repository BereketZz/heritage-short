import argparse, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
SB=ROOT/'storyboard.json'; OUT=ROOT/'outputs'; ASSETS=ROOT/'assets'; CACHE=OUT/'.cache'

def read_storyboard(): return json.loads(SB.read_text(encoding='utf-8'))
def hash_inputs(*values):
    h=hashlib.sha256()
    for value in values:
        if isinstance(value,Path) and value.exists(): h.update(value.read_bytes())
        else: h.update(json.dumps(value,sort_keys=True,ensure_ascii=False).encode())
    return h.hexdigest()
def log_call(stage,model,parameters,seed,started,cost_usd=None,status='ok',error=None):
    row={'time_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'stage':stage,'model':model,'parameters':parameters,'seed':seed,'latency_seconds':round(time.monotonic()-started,3),'cost_usd':cost_usd,'status':status}
    if error: row['error']=str(error)
    with (ROOT/'runs.jsonl').open('a',encoding='utf-8') as f: f.write(json.dumps(row,ensure_ascii=False)+'\n')
def validate():
    try:
        import jsonschema
    except ImportError: raise SystemExit('Install dependencies with: python -m pip install -r requirements.txt')
    data=read_storyboard(); schema=json.loads((ROOT/'schema/storyboard.schema.json').read_text(encoding='utf-8'))
    jsonschema.validate(data,schema)
    ids=[s['id'] for s in data['shots']]
    if len(ids)!=len(set(ids)): raise ValueError('Shot IDs must be unique')
    if not 60 <= sum(float(s['duration']) for s in data['shots']) <= 90: raise ValueError('Shot durations must total 60–90 seconds')
    print('Storyboard schema valid; shot duration total:',sum(float(s['duration']) for s in data['shots']),'seconds')
def cached(kind,shot,src_prompt):
    target=OUT/kind/f'{shot["id"]}.png'; keyfile=CACHE/kind/f'{shot["id"]}.sha256'
    source=ASSETS/kind/f'{shot["id"]}.png'; key=hash_inputs(src_prompt,source if source.exists() else 'no-source')
    if target.exists() and keyfile.exists() and keyfile.read_text().strip()==key: return target
    if source.exists():
        target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(source,target); keyfile.parent.mkdir(parents=True,exist_ok=True); keyfile.write_text(key); return target
    return None
def keyframes():
    data=read_storyboard()
    for s in data['shots']:
        image=cached('keyframes',s,{'prompt':s['image_prompt'],'style':data['style'],'seed':s['seed']})
        if not image: print(f'Missing keyframe {s["id"]}; add assets/keyframes/{s["id"]}.png (provider adapter is not configured).')
def shots():
    data=read_storyboard(); dest=OUT/'shots'; dest.mkdir(parents=True,exist_ok=True)
    for s in data['shots']:
        src=ASSETS/'shots'/f'{s["id"]}.mp4'; still=OUT/'keyframes'/f'{s["id"]}.png'; out=dest/f'{s["id"]}.mp4'
        if src.exists(): shutil.copy2(src,out); continue
        if not still.exists(): print('No shot or keyframe for',s['id']); continue
        # Local Ken Burns fallback. Stable per-shot geometry is cache-keyed on prompt and still bytes.
        key=hash_inputs(s['motion_prompt'],still); marker=CACHE/'shots'/f'{s["id"]}.sha256'
        if out.exists() and marker.exists() and marker.read_text().strip()==key: continue
        dur=float(s['duration']); fps=int(data['fps']); vf=f"scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,zoompan=z='min(zoom+0.0005,1.08)':d={int(dur*fps)}:s=1280x720:fps={fps},format=yuv420p"
        run(['ffmpeg','-y','-loop','1','-i',str(still),'-vf',vf,'-t',str(dur),'-an','-c:v','libx264','-preset','veryfast',str(out)])
        marker.parent.mkdir(parents=True,exist_ok=True); marker.write_text(key)
def run(cmd): subprocess.run(cmd,cwd=ROOT,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def assemble(aspect):
    data=read_storyboard(); shotsdir=OUT/'shots'; files=[shotsdir/f'{s["id"]}.mp4' for s in data['shots']]
    absent=[p.name for p in files if not p.exists()]
    if absent: raise SystemExit('Missing rendered shots: '+', '.join(absent)+'; add keyframes and run keyframes, then shots.')
    OUT.mkdir(exist_ok=True); manifest=OUT/f'concat_{aspect.replace(":","x")}.txt'
    manifest.write_text(''.join("file '"+str(f.resolve()).replace("'","\\'")+"'\n" for f in files),encoding='utf-8')
    w,h=(1080,1920) if aspect=='9:16' else (1920,1080)
    pic=OUT/f'picture_{aspect.replace(":","x")}.mp4'
    run(['ffmpeg','-y','-f','concat','-safe','0','-i',str(manifest),'-vf',f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1",'-r',str(data['fps']),'-c:v','libx264','-pix_fmt','yuv420p',str(pic)])
    # End card is generated as text in code, never baked into model imagery.
    end=OUT/'endcard.mp4'; card_d=float(data['end_card_seconds'])
    run(['ffmpeg','-y','-f','lavfi','-i',f'color=c=black:s={w}x{h}:d={card_d}:r={data["fps"]}','-vf',f"drawtext=text='{data['end_card_text']}':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/2",'-c:v','libx264','-pix_fmt','yuv420p',str(end)])
    joined=OUT/f'joined_{aspect.replace(":","x")}.mp4'; m=OUT/'end_concat.txt'; m.write_text(f"file '{pic.resolve()}'\nfile '{end.resolve()}'\n",encoding='utf-8')
    run(['ffmpeg','-y','-f','concat','-safe','0','-i',str(m),'-c','copy',str(joined)])
    # Attach optional full narration and score; duck music under narration if both exist.
    voice=ASSETS/'narration'/'full.wav'; music=ASSETS/'music'/'score.wav'; final=OUT/f'film_{aspect.replace(":","x")}.mp4'
    if voice.exists() and music.exists():
        run(['ffmpeg','-y','-i',str(joined),'-i',str(voice),'-stream_loop','-1','-i',str(music),'-filter_complex','[2:a][1:a]sidechaincompress=threshold=0.02:ratio=6:attack=300:release=1500[duck];[1:a][duck]amix=inputs=2:duration=first:weights=1 0.35[a]','-map','0:v','-map','[a]','-shortest','-c:v','copy','-c:a','aac','-b:a','192k',str(final)])
    elif voice.exists(): run(['ffmpeg','-y','-i',str(joined),'-i',str(voice),'-map','0:v','-map','1:a','-shortest','-c:v','copy','-c:a','aac',str(final)])
    elif music.exists(): run(['ffmpeg','-y','-i',str(joined),'-stream_loop','-1','-i',str(music),'-map','0:v','-map','1:a','-shortest','-c:v','copy','-c:a','aac',str(final)])
    else: shutil.copy2(joined,final); print('No audio tracks found; exported picture-only video.')
    print('Wrote',final)
def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
    for name in ['validate','keyframes','shots','music','narration','run'] : sub.add_parser(name)
    a=sub.add_parser('assemble'); a.add_argument('--aspect',choices=['9:16','16:9'],default='9:16')
    args=p.parse_args()
    try:
        if args.cmd=='validate': validate()
        elif args.cmd=='keyframes': validate(); keyframes()
        elif args.cmd=='shots': validate(); shots()
        elif args.cmd=='assemble': validate(); assemble(args.aspect)
        elif args.cmd in ('music','narration'): print(f'{args.cmd} stage: configure a provider in pipeline/providers.py or place approved assets under assets/.')
        elif args.cmd=='run':
            validate(); keyframes(); shots(); assemble('9:16'); assemble('16:9')
    except (subprocess.CalledProcessError,ValueError,FileNotFoundError) as e: raise SystemExit(str(e))
if __name__=='__main__': main()
