"""Independent stdlib launcher; native crashes/import failures become explicit receipts."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,tempfile,time,re
from project_brief import digest
VERSION='0.9.2'
CLI=Path(__file__).with_name('project_cli.py')

def engine_identity():
    base=CLI.parent; files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(base.glob('*')) if p.is_file() and p.suffix in ('.py','.json') and not p.name.startswith('test_')}
    for p in (base.parent/'plugin/skills/parametric-cad/scripts/paineis_livres.py',base.parent.parent/'scripts/paineis_livres.py'):
        if p.is_file():files['paineis_livres.py']=hashlib.sha256(p.read_bytes()).hexdigest();break
    return dict(workflow_version=VERSION,engine_files=files,engine_sha256=digest(files))

def setup_command():
    """Comando exato para preparar o ambiente, no checkout (tools/) ou no pacote (engine/tools/)."""
    script=CLI.parent.parent/'tools'/'setup_env.sh'
    return f'bash "{script}"' if script.is_file() else 'python -m venv ~/.atelie-venv && ~/.atelie-venv/bin/pip install -r requirements-observed.txt -r requirements-visual.txt'

def call_native(request, directory, label, timeout=180):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True);req=directory/(label+'-request.json');req.write_text(json.dumps(request,ensure_ascii=False,allow_nan=False),encoding='utf-8');out=directory/'outputs';out.mkdir(exist_ok=True)
    t=time.monotonic();stdout=stderr='';code=None;reason=None;response=None
    try:
        p=subprocess.run([sys.executable,str(CLI),str(req),'--output-root',str(out)],cwd=CLI.parent,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout,env={**os.environ,'MPLBACKEND':'Agg','PYTHONDONTWRITEBYTECODE':'1'});code=p.returncode;stdout=p.stdout;stderr=p.stderr
        try:response=json.loads(stdout)
        except (ValueError,TypeError):reason='CLI não retornou JSON válido (possível falha de importação/inicialização)'
        if not isinstance(response,dict) or response.get('ok') is not True or not isinstance(response.get('result'),dict) or code!=0:reason=reason or str((response or {}).get('message','CLI falhou') if isinstance(response,dict) else 'CLI falhou')
    except subprocess.TimeoutExpired as e:
        reason='tempo limite excedido';stdout=e.stdout or '';stderr=e.stderr or '';stdout=stdout.decode(errors='replace') if isinstance(stdout,bytes) else stdout;stderr=stderr.decode(errors='replace') if isinstance(stderr,bytes) else stderr
    except OSError as e:reason='falha ao iniciar CLI: '+str(e)
    (directory/(label+'-stdout.txt')).write_text(stdout,encoding='utf-8');(directory/(label+'-stderr.txt')).write_text(stderr,encoding='utf-8')
    missing=re.search(r"ModuleNotFoundError: No module named ['\"]([^'\"]+)['\"]",stderr)
    if missing:reason='dependência ausente: '+missing.group(1)+'; preparar ambiente isolado: '+setup_command()+' e repetir o preflight com o Python indicado'
    return dict(operation=request.get('operation'),request_sha256=digest(request),returncode=code,ok=reason is None,reason=reason,elapsed_s=round(time.monotonic()-t,3),stdout_sha256=hashlib.sha256(stdout.encode()).hexdigest(),stderr_tail=stderr[-1800:],result=response.get('result') if reason is None else None)

def probe(mode='cad',timeout=180):
    if mode not in ('cad','book'):raise ValueError('mode: cad ou book')
    identity=engine_identity();calls=[]
    required=('workflow.py','project_cli.py','project_brief.py','project.schema.json','requirements_registry.py','project_continuity.py','corrective_runner.py')
    missing=[name for name in required if not (CLI.parent/name).is_file()]
    if missing:
        return dict(mode=mode,native_available=False,execution_mode='unavailable',python=sys.version.split()[0],**identity,calls=[],missing_scripts=missing,reason='scripts do pacote ausentes: '+', '.join(missing)+'; restaurar o pacote antes de modelar',limitations=['preflight não executado'])
    with tempfile.TemporaryDirectory(prefix='atelie-preflight-') as temp:
        d=Path(temp);part=dict(id='P01',name='Amostra',profile=[[0,0],[60,0],[60,40],[0,40]],thickness=9,origin=[0,0,0],u=[1,0,0],normal=[0,0,1],blank=[60,40,9])
        c=call_native(dict(operation='create_project',arguments=dict(project_id='PREFLIGHT',parts=[part])),d,'01-create',timeout);calls.append(c)
        if c['ok']:
            p=c['result'];calls.append(call_native(dict(operation='export_project',arguments=dict(project=p)),d,'02-cad',timeout))
            if calls[-1]['ok']:
                target=Path(calls[-1]['result']['directory']);valid=all((target/n).is_file() and (target/n).stat().st_size>0 for n in ('montagem.step','revision.json','pecas.csv'))
                if not valid:calls[-1].update(ok=False,reason='exportação não produziu arquivos CAD obrigatórios')
            if mode=='book' and calls[-1]['ok']:
                args=dict(project=p,stages=[dict(title='Amostra',add=['P01'],instruction='Apresentar peça a seco.',check='Conferir dimensões.')],inventory=dict(schema_version='1.0',revision=1,units='mm',stock=[dict(id='CH01',material='compensado',width=200,height=200,thickness=9,grain='none',status='usable',note='somente smoke test')],tools=[]),assignments={'P01':dict(material='compensado',grain='none',rotate=True)},stock_basis='hypothetical')
                b=call_native(dict(operation='export_fabrication_book',arguments=args),d,'03-book',timeout);calls.append(b)
                if b['ok']:
                    target=Path(b['result']['directory']);valid=(target/'caderno.pdf').is_file() and (target/'caderno.pdf').stat().st_size>0 and b['result']['audit']['document_integrity'] is True
                    if not valid:b.update(ok=False,reason='caderno de teste incompleto ou auditoria falhou')
        ok=all(x['ok'] for x in calls)
        # Smoke files are temporary; retain only evidence, not unusable file paths.
        for c in calls:
            result=c.pop('result',None)
            if isinstance(result,dict):c['result_summary']={k:result[k] for k in ('project_id','revision','pages','verification','audit') if k in result}
    return dict(mode=mode,native_available=ok,execution_mode='native' if ok else 'unavailable',python=sys.version.split()[0],**identity,calls=calls,limitations=['teste deste ambiente; não comprova disponibilidade no ChatGPT/iPad','smoke temporário; não representa projeto do usuário'])
