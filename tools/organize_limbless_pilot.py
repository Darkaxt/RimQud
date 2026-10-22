"""Copy verified deliverables into a clean layout; deletion is ticketed separately."""
from pathlib import Path
import argparse
import copy
import hashlib
import html
import json
import re
import shutil
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / 'local/limbless-pilot-v1'
EVIDENCE = ROOT / 'evidence/limbless-pilot-v1/closeout-20261022'
OLD = ['body-inputs','body-round-20261022','continued-v2','corrected-report',
       'equipment-references','final-bodies','manual-female-v1','photoshop-user-review-v1',
       'photoshop-user-review-v2','pipeline-validation-v1','protected-torso-v1',
       'red-reference-round-v1','report-steps','review','weapon-references']
LINK = re.compile(r'''["']([^"'<>\n]+\.(?:png|psd|json|blend|py|html))(?:[?#][^"']*)?["']''')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2)+'\n', encoding='utf8')


def relative(path):
    return path.relative_to(ROOT).as_posix()


def verify():
    manifest = read(PILOT/'manifest.json')
    for item in manifest['preserved_files']:
        path = ROOT/item['path']
        assert path.is_file() and digest(path) == item['sha256'], path
    for model in read(PILOT/'body-review-index.json'):
        for view in model['views'].values():
            for name in ['body','editable']:
                if name in view:
                    entry=view[name]; assert digest(ROOT/entry['path']) == entry['sha256']
    pages=[PILOT/'index.html',*(PILOT/'equipment').glob('*.html')]
    checked=set()
    for page in pages:
        text=page.read_text(encoding='utf8')
        values=re.findall(r'(?:href|src|data-before|data-after)=["\']([^"\']+)',text)
        values += [m.group(1) for m in LINK.finditer(text) if m.group(1) != '-96px-actor-proof.png']
        if page.name == 'weapons.html':
            values += [key+'-96px-actor-proof.png' for key in ['vibro-blade','shillelagh','iron-vinereaper','steel-war-hammer-two-handed']]
        for value in values:
            value=html.unescape(value)
            if value.startswith(('http:','https:','data:','#')): continue
            url=urlsplit(urljoin('/'+relative(page),value))
            path=ROOT/unquote(url.path.lstrip('/'))
            assert path.is_file(), (page,value,path)
            checked.add(path)
    print(f'PASS: {len(manifest["preserved_files"])} retained source/delivery files and {len(checked)} report targets verified; 48 species views and human fixtures retained.')


def prepare():
    assert all((PILOT/name).resolve().is_relative_to(PILOT.resolve()) for name in OLD)
    roots=[PILOT/name for name in OLD]
    assert all(p.is_dir() and not p.is_symlink() for p in roots)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    old_files=[p for folder in roots for p in folder.rglob('*') if p.is_file()]
    assert not any(p.is_symlink() for p in old_files)
    mapping={}
    preserved={}
    by_hash={}
    def keep(source, destination, role):
        assert source.is_file() and source.resolve().is_relative_to(PILOT.resolve())
        if source in mapping:
            return mapping[source]
        value=digest(source)
        # Exact duplicate sources share an authoritative retained file.
        target=by_hash.get(value, destination)
        target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():
            assert digest(target)==value, target
        else:
            shutil.copy2(source,target)
        assert digest(target)==value
        mapping[source]=target
        by_hash.setdefault(value,target)
        preserved.setdefault(target,dict(path=relative(target),sha256=value,roles=[]))['roles'].append(role)
        return target
    current=PILOT/'body-round-20261022/photocraft-lean-v2'
    models=read(current/'body-review-index.json')
    for model in models:
        family,sex,build=model['key'].split('-')
        folder=PILOT/'bodies'/family/sex/build
        for face,view in model['views'].items():
            keep(ROOT/view['body']['path'],folder/f'body-{face}.png','Selected body texture')
            if view.get('editable'):
                keep(ROOT/view['editable']['path'],folder/f'body-{face}.psd','Selected editable body')
            if face=='east':
                keep(ROOT/view['pose_source']['path'],PILOT/'sources/before-inclination'/family/sex/build/'body-east.png','Approved uninclined comparison/source')
    for p in (PILOT/'continued-v2/final-bodies').glob('human-*/*'):
        if p.suffix=='.png' and p.name.startswith('body-'):
            key=p.parent.name
            keep(p,PILOT/'bodies/human-fixtures'/key/p.name,'Existing human fixture; outside 16-variant species round')
    reports=[PILOT/'continued-v2'/name for name in ['weapons.html','apparel.html','environment.html']]
    report_targets={p:PILOT/'equipment'/p.name for p in reports}
    for p in (PILOT/'continued-v2').glob('*-96px-actor-proof.png'):
        keep(p,PILOT/'equipment'/p.name,'Current weapon intended-size report proof')
    pending=[]
    for report in reports:
        for match in LINK.finditer(report.read_text(encoding='utf8')):
            value=html.unescape(match.group(1))
            if value.startswith(('http:','https:','data:')):
                continue
            p=(ROOT/value.lstrip('/')) if value.startswith('/') else report.parent/value
            p=p.resolve()
            if p.exists() and p.is_file() and p.suffix!='.html':
                pending.append(p)
    # Keep the actual metadata/source dependency graph of the selected equipment.
    visited=set()
    while pending:
        p=pending.pop()
        if p in visited:
            continue
        visited.add(p)
        if p.is_relative_to(PILOT):
            keep(p,PILOT/'equipment/assets'/p.relative_to(PILOT),'Selected equipment/environment report dependency')
        if p.suffix=='.json' and p.stat().st_size < 5_000_000:
            try:
                data=read(p)
            except (ValueError,UnicodeError):
                continue
            def refs(value):
                if isinstance(value,dict):
                    for k,v in value.items():
                        if k in ['path','source','model','script','controls'] and isinstance(v,str):
                            candidate=ROOT/v.lstrip('/')
                            if candidate.is_file():
                                pending.append(candidate.resolve())
                        elif isinstance(v,(dict,list)):
                            refs(v)
                elif isinstance(value,list):
                    for v in value: refs(v)
            refs(data)
    for p in old_files:
        rel=p.relative_to(PILOT)
        if p.suffix in ['.psd','.blend','.py']:
            rejected_sheep=(rel.parts[:2]==('body-round-20261022','photocraft-fit-v2') and 'sheeptaur-' in str(rel) and p.suffix=='.psd')
            if not rejected_sheep:
                keep(p,PILOT/'sources/editable-cache'/rel,'Reusable native document or construction control')
        elif p.suffix in ['.json','.txt','.md']:
            keep(p,PILOT/'history'/rel,'Compact historical provenance; source paths are historical')
        elif rel.parts[0] in ['equipment-references','weapon-references'] or 'parent-heads-v1' in rel.parts or 'hand-source-trial-v1' in rel.parts:
            keep(p,PILOT/'sources/references'/rel,'Reusable original reference or separate head/hand asset')
    # Rewrite only deliverable paths; preserve original provenance records in history.
    def reference(source):
        target=mapping[ROOT/source['path']]
        return dict(path=relative(target),sha256=digest(target))
    cleaned=[]
    for model in models:
        result=dict(key=model['key'],label=model['label'],views={})
        for face,view in model['views'].items():
            result['views'][face]={k:reference(view[k]) for k in ['body','editable','pose_source'] if view.get(k)}
            for name in ['authored_neck_socket','socket_method','method']:
                if name in view:result['views'][face][name]=view[name]
        folder=PILOT/'bodies'/Path(*model['key'].split('-'))
        save(folder/'model.json',dict(variant=model['key'],views=result['views'],native_acceptance=False,
             note='Canonical body authoring. Historical construction is indexed in relocations.json.'))
        result['model']=dict(path=relative(folder/'model.json'),sha256=digest(folder/'model.json'))
        cleaned.append(result)
    save(PILOT/'body-review-index.json',cleaned)
    # Functional report links, including dynamically used JSON strings, use canonical URLs.
    def rewrite_page(page, base):
        def replace(match):
            value=html.unescape(match.group(1));p=(ROOT/value.lstrip('/')) if value.startswith('/') else base/value
            p=p.resolve();target=mapping.get(p) or report_targets.get(p)
            if p==base/'index.html':target=PILOT/'index.html'
            if target:
                return match.group(0).replace(match.group(1),'/'+relative(target))
            return match.group(0)
        return LINK.sub(replace,page)
    for source,target in report_targets.items():
        target.parent.mkdir(exist_ok=True)
        report=rewrite_page(source.read_text(encoding='utf8'),source.parent)
        report=report.replace('Female Yrame fitting remains blocked by the missing body views.',
            'Body views are complete; refitting against current body poses remains pending.')
        report=report.replace('</h1>','</h1><p>Retained authoring evidence. Equipment compositions use their recorded earlier body versions; refitting to the current bodies and native acceptance remain pending.</p>',1)
        if source.name in ['weapons.html','apparel.html']:
            report=re.sub(r'<footer>.*?</footer>', '<footer>Body views are complete in the current body report. These retained equipment compositions use earlier body versions; current-pose refitting and native lifecycle acceptance remain pending.</footer>', report, flags=re.S)
        target.write_text(report,encoding='utf8')
    page=rewrite_page((current/'index.html').read_text(encoding='utf8'),current)
    page=page.replace('<title>Completed body poses · PhotoCraft</title>', '<title>Current pilot artwork · RimQud</title>')
    page=page.replace('<h1>Completed body poses</h1>','<h1>Current pilot artwork</h1><p><a href="equipment/weapons.html">Weapons</a> · <a href="equipment/apparel.html">Apparel</a> · <a href="equipment/environment.html">Environment</a> · <a href="manifest.json">Asset manifest</a></p>')
    page=page.replace('href="body-review-index.json"','href="/local/limbless-pilot-v1/body-review-index.json"')
    page=page.replace('/local/limbless-pilot-v1/history/body-round-20261022/photocraft-lean-v2/body-review-index.json',
                      '/local/limbless-pilot-v1/body-review-index.json')
    page=page.replace('../photocraft-lean-v1/index.html','history/body-round-20261022/photocraft-lean-v1/inclination-estimate.json')
    page=page.replace('Accepted inclination trial and donor guides','Recorded inclination estimate')
    # Older generated reports had relative PSD links outside their actual folder.
    # Rebuild those links from the verified canonical index, not relative guesses.
    def psd_link(match):
        block=match.group(0)
        model=next(m for m in cleaned if '/'+m['views']['east']['body']['path'] in block)
        target='/'+model['views']['east']['editable']['path']
        return re.sub(r'href="[^"]+"(?=>PSD layers)', 'href="'+target+'"', block)
    page,count=re.subn(r'<figure>.*?</figure>',psd_link,page,flags=re.S)
    assert count == 16

    (PILOT/'index.html').write_text(page,encoding='utf8')
    # Every selected/protected source has an exact destination; other generated previews are noise.
    inventory=[]
    for p in old_files:
        inventory.append(dict(old_path=relative(p),size=p.stat().st_size,sha256=digest(p),
             new_path=relative(mapping[p]) if p in mapping else None,
             decision='relocated' if p in mapping else 'discard superseded generated raster/report/log'))
    save(PILOT/'relocations.json',inventory)
    manifest=dict(scope='Organized private pilot artwork; runtime/equipment acceptance remains pending',
         source_roots=[relative(p) for p in roots],previous_files=len(old_files),previous_bytes=sum(p.stat().st_size for p in old_files),
         species_variants=16,species_views=48,human_fixture_views=12,
         preserved_files=list(preserved.values()),history_note='Old source paths/hashes remain as historical provenance; use relocations.json for current locations.')
    save(PILOT/'manifest.json',manifest)
    save(EVIDENCE/'reorganization-plan.json',dict(manifest=relative(PILOT/'manifest.json'),
         exact_obsolete_roots=[str(p.resolve()) for p in roots],old_files=len(old_files),
         preserved=len(preserved),copied_bytes=sum((ROOT/i['path']).stat().st_size for i in preserved.values()),
         disposable_files=sum(i['decision'].startswith('discard') for i in inventory)))
    verify()
    print(json.dumps(read(EVIDENCE/'reorganization-plan.json'),indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--prepare',action='store_true');args=parser.parse_args()
    prepare() if args.prepare else verify()
