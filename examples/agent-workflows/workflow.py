"""Run a free sample or explicitly authorize ONE RapidAPI data request."""
import argparse,json,os,time,uuid,urllib.request,urllib.error
from pathlib import Path
from datetime import datetime,timezone

HERE=Path(__file__).resolve().parent
CONFIG={
 'property':('property-sample.json','property-comparable-sales.p.rapidapi.com','/v1/comps?market=uk&postcode=SW1A1AA&months=24&limit=3'),
 'economic':('economic-sample.json','us-inflation-jobs-and-interest-rate-trends.p.rapidapi.com','/indicators/payroll_employment/analysis?window=12')}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def validate(workflow,data,mode):
    if not isinstance(data,dict):raise ValueError('Expected JSON object')
    if workflow=='property':
        if not isinstance(data.get('results'),list) or not isinstance(data.get('_meta'),dict):raise ValueError('Missing sale evidence or metadata')
        if data['_meta'].get('currency')!='GBP':raise ValueError('Expected GBP evidence')
    elif mode=='sample':
        if not data.get('sample_notice') or not isinstance(data.get('analyses'),list):raise ValueError('Expected dated economic sample')
    elif data.get('indicator_id')!='payroll_employment':raise ValueError('Unexpected indicator; inspect API response schema')

def run(workflow,live=False,allow_billable=False,output=Path('evidence'),events=None):
    if live and not allow_billable:raise ValueError('Live access requires --allow-billable-request and your subscribed RAPIDAPI_KEY. One request, no retries.')
    filename,host,path=CONFIG[workflow]
    request_id=str(uuid.uuid4()); started=time.monotonic();mode='live' if live else 'sample'
    if live:
        key=os.environ.get('RAPIDAPI_KEY')
        if not key:raise ValueError('Set your own subscribed RAPIDAPI_KEY privately in the environment.')
        req=urllib.request.Request('https://'+host+path,headers={'X-RapidAPI-Key':key,'X-RapidAPI-Host':host,'User-Agent':'nwca-agent-starter/1.0','X-Request-ID':request_id})
        try:
            with urllib.request.build_opener(NoRedirect).open(req,timeout=35) as response:
                raw=response.read(2_000_001)
                if len(raw)>2_000_000:raise ValueError('Response exceeded 2 MB limit')
                data=json.loads(raw)
        except urllib.error.HTTPError as exc:raise ValueError(f'API returned HTTP {exc.code}. Check subscription, scope and quota. No automatic retry.') from None
        except urllib.error.URLError:raise ValueError('Request failed or timed out; check provider usage before retrying.') from None
    else:data=json.loads((HERE/filename).read_text(encoding='utf8'))
    validate(workflow,data,mode)
    envelope={'workflow':workflow,'mode':mode,'request_id':request_id,'retrieved_at':datetime.now(timezone.utc).isoformat(),
      'notice':'Bundled dated sample; not current data' if not live else 'Live API delivery; source observation dates may lag retrieval',
      'data':data}
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    target=output/f'{workflow}-{request_id}.json'
    target.write_text(json.dumps(envelope,indent=2),encoding='utf8')
    if events:
        # Local-only opt-in observations, not publisher telemetry or billing evidence.
        with Path(events).open('a',encoding='utf8') as f:f.write(json.dumps({'timestamp':envelope['retrieved_at'],'request_id':request_id,'workflow':workflow,'mode':mode,'event':'evidence_saved','duration_ms':round((time.monotonic()-started)*1000),'scope':'local_client_observation'})+'\n')
    return target

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('workflow',choices=CONFIG);p.add_argument('--live',action='store_true');p.add_argument('--allow-billable-request',action='store_true')
    p.add_argument('--output',type=Path,default=Path('evidence'));p.add_argument('--events',type=Path,help='Optional local JSONL events; no telemetry is sent')
    a=p.parse_args()
    try:print(run(a.workflow,a.live,a.allow_billable_request,a.output,a.events))
    except (ValueError,OSError) as exc:p.exit(1,str(exc)+'\n')
