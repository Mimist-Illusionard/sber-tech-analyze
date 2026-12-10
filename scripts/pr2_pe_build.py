"""Run the native builder and preserve the candidate until acceptance."""
import shutil
import subprocess
from task007_common import *
from pr2_pe_prepare import OUT,MAT,STAGE,CHECKPOINT

def main():
    cfg=load_json(MAT/'build.json');candidate=STAGE/'model.archimate';export=ROOT/'exports/PR2-PE'
    export.mkdir(parents=True,exist_ok=True);(export/'navigation').mkdir(exist_ok=True)
    before=load_json(OUT/'before.json');previous=load_json(OUT/'native-result.json') if (OUT/'native-result.json').exists() else None
    if previous and candidate.exists():
        if sha(candidate)!=previous['model_sha256']:raise ValueError('Candidate modified outside build')
        source=candidate
    else:source=CHECKPOINT
    cfg.update(input=str(source),output=str(candidate),receipt=str(STAGE/'receipt.json'),export_dir=str(export),dock_export_dir=str(export/'navigation'))
    save_json(ROOT/'.runtime/pr2-pe-build.json',cfg)
    start_sha=sha(candidate) if previous and candidate.exists() else None
    shell=shutil.which('pwsh') or shutil.which('powershell')
    p=subprocess.run([shell,'-NoProfile','-File',str(ROOT/'scripts/archi-cli.ps1'),'--script.runScript',str(ROOT/'scripts/pr2_pe_model.ajs'),'--abortOnException'],
        cwd=ROOT,capture_output=True,encoding='utf-8',errors='replace')
    save(OUT/'native-build.log',p.stdout+'\n'+p.stderr)
    if 'PR2_PE_NATIVE_OK' not in p.stdout:raise RuntimeError('Native build failed: '+p.stdout[-2200:]+p.stderr[-1000:])
    receipt=load_json(STAGE/'receipt.json');receipt.update(model_sha256=sha(candidate),byte_identical_to_previous_run=start_sha==sha(candidate),
        input_sha256=before['model_sha256'],export_sha256={relative(p):sha(p) for p in export.rglob('*') if p.is_file()})
    save_json(OUT/'native-result.json',receipt)
    print(p.stdout.strip());print('Idempotence:',receipt['byte_identical_to_previous_run'])

if __name__=='__main__':main()
