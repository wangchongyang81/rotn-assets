import pathlib, sys, re
A=pathlib.Path('art/prompts/anchors')
R=pathlib.Path('review/contradictions-2026-12-01'); R.mkdir(parents=True,exist_ok=True)
POSE_OLD=['(kneeling','M position legs:1.3)','knees wide apart','feet together','sitting on heels']
POSE_NEW=['(kneeling, M-spread:1.5)','knees splayed wide','feet planted wide','sitting low']
HAND_OLD=['palms on thighs','hands resting on knees']
HAND_NEW=['hands between the thighs','fingers parting the labia']
SPREAD=['(spread labia:1.4)','labia parted and open','vagina spread and clearly visible']
POS_BASE={'film grain','bare head','contract stole','circlet','headdress','head ornament'}
NEG_BASE={'hands over crotch','clasped hands','hands covering crotch','circlet','headdress','head ornament','anime style','sketch','lineart','ink linework'}
FLAG=['soft key','hard key','bright even light','bright even lighting','high warm sun','flat even lighting','strong microcontrast','heat haze','dry grassland','dust','water at the hips','moss','sand','clay','kiln','salt','ash','snow','cave','river','sea']
def toks(l): return [t.strip() for t in l.split(',') if t.strip()]
def find_run(t,run):
    n=len(run)
    for i in range(len(t)-n+1):
        if t[i:i+n]==run: return i
    return -1
def dedupe(t,ch):
    s=set(); o=[]
    for x in t:
        if x.lower() in s: ch.append('dup:'+x); continue
        s.add(x.lower()); o.append(x)
    return o
def pos_line(l,ch,spread=True):
    t=toks(l)
    i=find_run(t,POSE_OLD)
    if i>=0: t[i:i+5]=POSE_NEW; ch.append('pose')
    else:
        for o,n in zip(POSE_OLD,POSE_NEW):
            if o in t: t[t.index(o)]=n; ch.append('pose-tok:'+o)
    if spread and '(spread labia:1.4)' not in t:
        j=t.index('(front view:1.5)') if '(front view:1.5)' in t else len(t)
        t[j:j]=SPREAD; ch.append('spread')
    i2=find_run(t,HAND_OLD)
    if i2>=0: t[i2:i2+2]=HAND_NEW; ch.append('hands')
    else:
        had=any(o in t for o in HAND_OLD)
        for o in HAND_OLD:
            if o in t: t.pop(t.index(o)); ch.append('hands-drop:'+o)
        if had:
            k=t.index('(spread labia:1.4)')+3 if '(spread labia:1.4)' in t else len(t)
            t[k:k]=HAND_NEW; ch.append('hands-ins')
    keep=[]
    for x in t:
        bx,w=base(x)
        if bx in POS_BASE or any(bx.endswith(' '+q) for q in POS_BASE): ch.append('posdrop:'+x)
        else: keep.append(x)
    return collapse(keep,ch)
def base(x):
    s=x.strip()
    if s.startswith('(') and s.endswith(')'): s=s[1:-1]
    w=''
    if ':' in s: s,w=s.rsplit(':',1)
    return s.strip().lower(), w.strip()
def collapse(t,ch):
    if 'sitting on heels' in t: t.remove('sitting on heels'); ch.append('drop:sitting on heels')
    if '(kneeling, M-spread:1.5)' in t:
        out=[]
        for x in t:
            if x=='M-spread:1.5)': ch.append('collapse-mspread'); continue
            out.append(x)
        return out
    if '(kneeling' in t and 'M-spread:1.5)' in t:
        i=min(t.index('(kneeling'),t.index('M-spread:1.5)'))
        t=[x for x in t if x not in ('(kneeling','M-spread:1.5)')]
        t.insert(i,'(kneeling, M-spread:1.5)'); ch.append('merge-mspread')
    return t
def neg_line(l,ch):
    t=toks(l)
    keep=[]
    for x in t:
        bx,w=base(x)
        if bx=='halo':
            if w!='1.6': ch.append('negdrop:'+x); continue
            keep.append(x); continue
        if bx in NEG_BASE: ch.append('negdrop:'+x); continue
        keep.append(x)
    return keep
NEG_ADD=['knees together','knees closed','hands on thighs','closed legs']
dry = len(sys.argv)>1 and sys.argv[1]=='dry'
rep={}
for f in sorted(A.glob('*.txt')):
    if f.stem=='tpose': continue
    ch=[]; out=[]; mode=None; pending=False; ppending=False
    for ln in f.read_text().split('\n'):
        if ln.startswith('negative:'):
            rest=ln[9:].strip(); mode='neg'
            if rest:
                t=neg_line(rest,ch)
                for a in NEG_ADD:
                    if a not in t: t.insert(0,a); ch.append('negadd:'+a)
                out.append('negative: '+', '.join(dedupe(t,ch))+',')
            else:
                out.append('negative:'); pending=True
            continue
        if ln.startswith('positive:'):
            rest=ln[9:].strip(); mode='pos'
            if rest:
                out.append('positive: '+', '.join(dedupe(pos_line(rest,ch),ch)))
            else:
                out.append('positive:'); ppending=True
            continue
        if not ln.strip(): out.append(ln); continue
        if mode=='neg':
            t=neg_line(ln,ch)
            if pending:
                for x in NEG_ADD:
                    if x not in t: t.insert(0,x); ch.append('negadd:'+x)
                pending=False
            out.append(', '.join(dedupe(t,ch))+',')
        else:
            t=pos_line(ln,ch,spread=not ppending)
            if ppending:
                j=t.index('(front view:1.5)') if '(front view:1.5)' in t else len(t)
                t[j:j]=SPREAD; ppending=False
            out.append(', '.join(dedupe(t,ch)))
    rep[f.stem]=(ch,[x for x in FLAG if any(x in o for o in out)])
    if dry and f.stem in ('arya','diva','gauri'):
        ol=f.read_text().split('\n')
        for k,o in enumerate(ol[3].split(',')):
            if k<10: print('OLDNEG',k,repr(o.strip()))
        for k,o in enumerate(out[3].split(',')):
            if k<10: print('NEWNEG',k,repr(o.strip()))
        print('lines',len(out),'l1',repr(out[0]),'l2head',repr(out[1][:40]),'l3',repr(out[2]))
        if f.stem=='arya':
            pt=[x.strip() for x in out[1].split(',') if x.strip()]
            print('ARYA_MS',sum(1 for x in pt if 'M-spread' in x),'ARYA_SPREAD',sum(1 for x in pt if 'spread labia' in x))
            for k,x in enumerate(pt):
                if any(kk in x for kk in ('kneel','M-spread','M position','splayed','planted','sitting','spread labia','hands between','parting','front view')): print('ARYA_P',k,repr(x))
    else: f.write_text('\n'.join(out))
if not dry:
    with open(R/'REPORT.md','w') as w:
        w.write('# contradiction sweep, 33 anchors (tpose superseded)\n\n')
        for n,(ch,fl) in rep.items():
            w.write(f'## {n}\n- changed: {", ".join(ch) or "none"}\n- flagged: {", ".join(fl) or "none"}\n')
    print('written')
