"""Read all ten source packages, compare indexes, and snapshot the live repository."""
from collections import Counter
import subprocess
import zipfile
from task007_common import *

def main():
    REPORTS.mkdir(parents=True,exist_ok=True)
    before_path=REPORTS/'before.json'
    if not before_path.exists():
        candidates=list(DEST.rglob('*'))+[ROOT/'research/sources.csv',ROOT/'research/claims.csv']
        candidates += [ROOT/n for n in ['AGENTS.md','ROADMAP.md','README.md','tests/test_task006.py']]
        snapshots={}
        for p in candidates:
            if p.is_file():
                name=relative(p);save(SNAP/name,p.read_bytes());snapshots[name]=sha(p)
        protected={relative(p):sha(p) for d in ['models','exports','backups'] for p in (ROOT/d).rglob('*')
            if p.is_file() and not p.is_relative_to(SNAP)}
        protected.update({relative(p):sha(p) for p in (ROOT/'research').rglob('*')
            if p.is_file() and p.name not in {'sources.csv','claims.csv'}})
        external=load_json(ROOT/'reports/task-006-before.json')['external_source']
        git=lambda *a:subprocess.run(['git','-c','safe.directory='+ROOT.as_posix(),*a],cwd=ROOT,
            capture_output=True,encoding='utf-8').stdout
        save_json(before_path,{'snapshot':snapshots,'protected':protected,'external_source':external,
            'external_sha256':sha(external),'git_status':git('status','--short'),'git_head':git('rev-parse','HEAD').strip(),
            'old_sources':records(ROOT/'research/sources.csv'),'old_claims':records(ROOT/'research/claims.csv'),
            'working_model_sha256':sha(ROOT/'models/sbertech.archimate')})
    before=load_json(before_path)
    for name,digest in before['snapshot'].items():
        if sha(SNAP/name)!=digest:raise ValueError('Snapshot changed '+name)
    tables,markdown,counts=collect()
    material={relative(p):sha(p) for package in PACKETS for p in (ROOT/'tasks'/package).rglob('*') if p.is_file()}
    mismatches=[];checked=0
    for index in (ROOT/'tasks/TASK-007-consolidated/indexes').glob('*.csv'):
        for row in records(index):
            if 'origin_file' not in row:continue
            path=ROOT/row['origin_file'];n=int(row['origin_row'])
            source=records(path)[n-2];checked+=1
            for k,v in row.items():
                if k not in {'origin_file','origin_row'} and v!=source.get(k,''):
                    mismatches.append({'index':relative(index),'origin_file':row['origin_file'],'origin_row':n,'field':k})
    old={x['source_id']:x for x in before['old_sources']};incoming={};conflicts=[]
    for row in tables['sources.csv']:
        sid=row['source_id'];url=canonical(row['url'])
        if sid in incoming and canonical(incoming[sid]['url'])!=url:raise ValueError('Internal packet source collision '+sid)
        incoming.setdefault(sid,row)
    highest=max(int(k[2:]) for k in set(old)|set(incoming))
    for sid,row in sorted(incoming.items()):
        if sid in old and canonical(old[sid]['url'])!=canonical(row['url']):
            highest+=1
            conflicts.append({'conflict_id':'SRC-'+sid,'incoming_source_id':sid,'local_url':old[sid]['url'],
                'incoming_url':row['url'],'canonical_source_id':f'S-{highest:03}',
                'resolution':'user_approved_reassign_incoming_preserve_original_history','origin_file':row['origin_file']})
    archives=[]
    for row in records(ROOT/'tasks/TASK-007-consolidated/manifest.csv'):
        found=list((ROOT/'prerequisites').rglob(row['archive']))
        if not found:archives.append({**row,'check':'NOT RUN','reason':'Archive absent; extracted files audited separately'});continue
        p=found[0]
        with zipfile.ZipFile(p) as z:bad=z.testzip()
        archives.append({**row,'actual_sha256':sha(p),'check':'PASS' if sha(p)==row['sha256'] and bad is None else 'FAIL'})
    audit={'state':'audited','package_counts':counts,'files':len(material),'cards':sum(x['cards'] for x in counts),
        'csv_rows':{k:len(v) for k,v in tables.items()},'index_rows_checked':checked,'index_mismatches':mismatches,
        'source_id_collisions':conflicts,'archive_checks':archives,'material_sha256':material,
        'markdown_files_read':len(markdown),'prior_source_count':len(old),'prior_claim_count':len(before['old_claims'])}
    audit['specification_sha256']={relative(p):sha(p) for p in
        [ROOT/'START-TASK-007.md',ROOT/'PRODUCT-COMPARISON-addendum.md']+
        [p for p in (ROOT/'tasks/TASK-007-consolidated').rglob('*') if p.is_file()]}
    save_json(REPORTS/'audit.json',audit);save(REPORTS/'source-conflicts.csv',csv_data(conflicts))
    if mismatches:raise ValueError('Index/source mismatches; inspect audit')
    print(json.dumps({k:audit[k] for k in ['files','cards','csv_rows','index_rows_checked','index_mismatches']},ensure_ascii=False))
    print('Snapshot protected; URL collisions:',len(conflicts))

if __name__=='__main__':main()
