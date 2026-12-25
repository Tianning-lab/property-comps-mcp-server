"""One bounded England/Wales sold-price request. Inspection is free by default.

Python 3.10+. Install: pip install 'cdp-sdk' 'x402[evm,httpx]'
Paying requires your own CDP credentials and a funded CDP buyer account.
"""
import argparse
import asyncio
import base64
import json
import os
from pathlib import Path
import httpx

URL='https://api.nwc-advisory.com/agent-payments/comps'
RESOURCE_URL=URL
NETWORK='eip155:8453'
USDC='0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913'
SELLER='0x702De5cee7c252186Dc4272400DEa7E809B98Ecb'

def allowed(version,requirements):
    return [r for r in requirements if version==2 and r.scheme=='exact'
            and r.network==NETWORK and r.asset.lower()==USDC.lower()
            and r.pay_to.lower()==SELLER.lower() and int(r.get_amount())==10000]

def check_challenge(response):
    from x402.schemas import PaymentRequirements
    if response.status_code!=402:
        raise ValueError('Expected HTTP 402; received '+str(response.status_code))
    challenge=json.loads(base64.b64decode(response.headers['payment-required']))
    if challenge.get('resource',{}).get('url')!=RESOURCE_URL:
        raise ValueError('Unexpected resource URL')
    requirements=[PaymentRequirements.model_validate(r) for r in challenge['accepts']]
    if len(allowed(challenge['x402Version'],requirements))!=1:
        raise ValueError('Payment terms differ from approved 0.01 Base USDC purchase')
    return challenge

def summarize(data):
    # Returned-row statistics are deliberately not presented as area-wide values.
    return {'scope':'England and Wales recorded property sales',
            'currency':data.get('_meta',{}).get('currency'),
            'source_data_through':data.get('_meta',{}).get('data_through'),
            'returned_records':len(data.get('results',[])),
            'query':data.get('query_params'),
            'sales':[{'date':r.get('date'),'price':r.get('price'),'postcode':r.get('postcode'),
                      'property_type':r.get('property_type'),'distance_miles':r.get('distance_miles')}
                     for r in data.get('results',[])],
            'caution':'Historical nearby sale evidence; not a valuation of a specific property.'}

async def main(args):
    params={'market':'uk','postcode':args.postcode,'months':args.months,'limit':args.limit}
    async with httpx.AsyncClient(timeout=45,follow_redirects=False) as http:
        challenge=check_challenge(await http.get(URL,params=params))
    print('Verified: 0.01 USDC, Base mainnet, NWCA recipient; up to',args.limit,'records.')
    if not args.pay:
        print('Inspection only: no wallet accessed and no payment made. Add --pay to purchase once.')
        return
    from cdp import CdpClient
    from cdp.evm_local_account import EvmLocalAccount
    from x402 import x402Client
    from x402.http.clients import x402HttpxClient
    from x402.mechanisms.evm import EthAccountSigner
    from x402.mechanisms.evm.exact import ExactEvmScheme
    account_name=os.environ.get('CDP_BUYER_ACCOUNT_NAME')
    if not account_name:
        raise ValueError('Set CDP_BUYER_ACCOUNT_NAME to your existing funded CDP account name')
    for key in ('CDP_API_KEY_ID','CDP_API_KEY_SECRET','CDP_WALLET_SECRET'):
        if not os.environ.get(key): raise ValueError('Missing '+key)
    if args.output.exists(): raise ValueError('Output folder already exists; choose a new folder and review previous receipts before another purchase')
    async with CdpClient(max_network_retries=0) as cdp:
        account=await cdp.evm.get_account(name=account_name)
        print('Buyer account:',account.address)
        client=x402Client()
        client.register(NETWORK,ExactEvmScheme(EthAccountSigner(EvmLocalAccount(account))))
        client.set_spend_controls({'max_amount_per_payment':'$0.01'})
        client.register_policy(allowed)
        args.output.mkdir(parents=False,exist_ok=False)
        (args.output/'attempt.json').write_text(json.dumps({'url':URL,'params':params,'maximum_usdc':'0.01','buyer':account.address}),encoding='utf-8')
        async with x402HttpxClient(client,timeout=120,follow_redirects=False) as http:
            response=await http.get(URL,params=params)
            await response.aread()
        header=response.headers.get('payment-response')
        receipt=json.loads(base64.b64decode(header)) if header else None
        (args.output/'receipt.json').write_text(json.dumps({'http_status':response.status_code,'settlement':receipt},indent=2),encoding='utf-8')
        if response.status_code!=200 or not receipt or not receipt.get('success'):
            raise RuntimeError('No successful result. Inspect receipt.json before retrying. HTTP '+str(response.status_code))
        data=response.json()
        (args.output/'evidence.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
        print(json.dumps(summarize(data),indent=2))
        print('Full source evidence and settlement receipt saved in',args.output)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--postcode',default='SW1A1AA')
    parser.add_argument('--months',type=int,default=24,choices=range(1,121),metavar='1..120')
    parser.add_argument('--limit',type=int,default=3,choices=range(1,26),metavar='1..25')
    parser.add_argument('--pay',action='store_true',help='Authorize one real 0.01 USDC request')
    parser.add_argument('--output',type=Path,default=Path('uk-evidence'))
    args=parser.parse_args()
    try: asyncio.run(main(args))
    except Exception as exc:
        # SDK/network errors must not expose credentials in logs.
        message=str(exc)
        for key in ('CDP_API_KEY_ID','CDP_API_KEY_SECRET','CDP_WALLET_SECRET'):
            value=os.environ.get(key)
            if value: message=message.replace(value,'[REDACTED]')
        print(type(exc).__name__+': '+message[:600])
        raise SystemExit(1)
