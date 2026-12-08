import json,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
env=dict(os.environ,NO_COLOR='1')
def run(args):
    name,cmd=args
    p=subprocess.run(cmd,capture_output=True,text=True,env=env)
    open(f'run_{name}.json','w').write(p.stdout or p.stderr)
    try:
        d=json.loads(p.stdout)
        return name,d.get('status'),d.get('providerResponseStatus') or d.get('provider_response_status'),(d.get('cost') or {}).get('value')
    except Exception: return name,'PARSEFAIL',(p.stdout+p.stderr)[:200],None
def runall(jobs,workers=6):
    with ThreadPoolExecutor(workers) as ex:
        for r in ex.map(run,jobs): print(*r)
