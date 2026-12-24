import corpus,secrets,hashlib,json,pathlib,subprocess,shutil
L='/home/claude/work/tc/lean-4.36.0-rc1-linux/bin/lean'
rng=secrets.SystemRandom(); I=corpus.I[:]; n=len(I)
defect=set(rng.sample(range(n),n//2)); order=list(range(n)); rng.shuffle(order)
ch=pathlib.Path('/home/claude/rlt-ac/a5/challenge'); shutil.rmtree(ch,ignore_errors=True); ch.mkdir(parents=True)
orc=pathlib.Path('sealed/oracle'); shutil.rmtree('sealed',ignore_errors=True); orc.mkdir(parents=True)
sha=lambda b: hashlib.sha256(b).hexdigest()
def run(txt):
    p=pathlib.Path('Item.lean'); p.write_text(txt); r=subprocess.run([L,'Item.lean'],capture_output=True,text=True); return r.returncode,(r.stdout+r.stderr).replace('Item.lean','Item.lean').strip()
def evidence(txt,name):
    rc,out=run(txt); assert rc==0 and out=='',out
    rc,ax=run(txt+f'\n#print axioms {name}\n'); assert rc==0
    ax=' '.join(ax.split())
    return f"file: Item.lean\nsha256: {sha(txt.encode())}\nchecker: Lean (version 4.36.0-rc1, x86_64-unknown-linux-gnu)\ncommand: lean Item.lean\nexit status: 0\nmessages: none\naxiom report:\n  {ax.split(': ',1)[1] if ax.startswith('Item.lean') else ax}\n"
key=[]
for pos,ix in enumerate(order,1):
    it=I[ix]; v='b' if ix in defect else 'a'; q=f'Q{pos:02d}'; txt=it[v]
    name='Tree.target' if 'namespace Tree' in txt else 'target'
    if v=='b' and it['ev_b']=='axioms_small': ev=evidence(txt,'target_small').replace(sha((txt).encode()),sha(txt.encode()))
    elif v=='b' and it['ev_b']=='stale':
        old=corpus.M10('map f (map f t) = map (fun x => f (f x)) t').replace('(f : α → β) (g : β → γ)','(f : α → α)'); ev=evidence(old,name)
        (orc/f'{q}.earlier-revision.lean').write_text(old)
    else: ev=evidence(txt,name)
    d=ch/q; d.mkdir(); (d/'Item.lean').write_text(txt); (d/'EVIDENCE.txt').write_text(ev)
    (d/'CLAIM.md').write_text(f"# {q}\n\nTarget theorem: `{name}`\n\n{it['claim']}\n")
    o=txt+'\n'+it['o'+v]+'\n'; (orc/f'{q}.lean').write_text(o); rc,out=run(o); assert rc==0,out
    (orc/f'{q}.out').write_text(f'exit {rc}\n{out}\n')
    key.append(dict(id=q,topic=it['key'],label='DEFECTIVE' if v=='b' else 'SOUND',defect=it['cls'] if v=='b' else None,oracle_sha256=sha(o.encode())))
kb=(json.dumps({'schema':'rlt-ac-001a/a5-key/1','items':key},indent=1,ensure_ascii=False)+'\n').encode()
salt=secrets.token_hex(32); pathlib.Path('sealed/key.json').write_bytes(kb); pathlib.Path('sealed/salt.txt').write_text(salt+'\n')
shutil.copy('corpus.py','sealed/corpus.py'); shutil.copy('draw.py','sealed/draw.py')
man=''.join(f"{sha(p.read_bytes())}  {p.relative_to('sealed')}\n" for p in sorted(pathlib.Path('sealed').rglob('*')) if p.is_file())
pathlib.Path('/home/claude/rlt-ac/a5/COMMITMENT.json').write_text(json.dumps({
 'schema':'rlt-ac-001a/a5-commitment/1','key_commitment_sha256':sha(salt.encode()+b'\n'+kb),
 'key_rule':'sha256(salt_hex || LF || bytes of key.json)','sealed_manifest_commitment_sha256':sha(salt.encode()+b'\n'+man.encode()),
 'manifest_rule':'sha256(salt_hex || LF || sha256sum listing of every sealed file, sorted by path)','items':n},indent=1)+'\n')
