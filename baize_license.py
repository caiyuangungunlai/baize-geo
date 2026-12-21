#!/usr/bin/env python3
"""BAIZE GEO licensing: offline HMAC license keys, plans, reseller commission.
Secret only from env BAIZE_LICENSE_SECRET (never commit). Soft gate: sell service/data, not lock."""
import argparse, base64, hashlib, hmac, json, os, time
PLANS={
 "free":{"price_cny":0,"brands":1,"prompts":10,"white_label":False,"resale":False,"label":"免费版 审计+生成"},
 "pro":{"price_cny":99,"brands":1,"prompts":50,"white_label":False,"resale":False,"label":"Pro ¥99/月 1品牌"},
 "growth":{"price_cny":299,"brands":3,"prompts":150,"white_label":True,"resale":False,"label":"Growth ¥299/月 3品牌白标报告"},
 "agency":{"price_cny":999,"brands":10,"prompts":500,"white_label":True,"resale":True,"label":"Agency ¥999/月 10品牌可转售"},
 "reseller":{"price_cny":2999,"brands":25,"prompts":1500,"white_label":True,"resale":True,"label":"分销合伙人 ¥2999/月 25品牌"},
}
def _secret():
    s=os.environ.get("BAIZE_LICENSE_SECRET","")
    if len(s)<16: raise SystemExit("先设 BAIZE_LICENSE_SECRET(>=16位,只放环境变量)")
    return s.encode()
def issue(plan,customer,days=30):
    if plan not in PLANS: raise SystemExit(f"plan可选 {list(PLANS)}")
    payload={"plan":plan,"customer":customer,"exp":int(time.time())+days*86400,"brands":PLANS[plan]["brands"],"prompts":PLANS[plan]["prompts"]}
    raw=base64.urlsafe_b64encode(json.dumps(payload,ensure_ascii=False).encode()).decode().rstrip("=")
    sig=hmac.new(_secret(),raw.encode(),hashlib.sha256).hexdigest()[:16].upper()
    return f"BAIZE-{plan.upper()}-{raw}.{sig}"
def verify(key):
    try:
        body,sig=key.rsplit(".",1); raw=body.split("-",2)[2]
        exp=hmac.new(_secret(),raw.encode(),hashlib.sha256).hexdigest()[:16].upper()
        if not hmac.compare_digest(sig,exp): return {"ok":False,"reason":"签名不对"}
        p=json.loads(base64.urlsafe_b64decode(raw+"="*(-len(raw)%4)))
        if p["exp"]<time.time(): return {"ok":False,"reason":"已过期","payload":p}
        return {"ok":True,"payload":p,"plan":PLANS[p["plan"]]}
    except Exception as e: return {"ok":False,"reason":str(e)}
def commission(sales_cny,rate=0.30): return {"sales":sales_cny,"rate":rate,"commission":round(sales_cny*rate,2),"note":"分销30%起,Agency客户续费同比例;以实际到账为准"}
if __name__=="__main__":
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest="cmd")
    s.add_parser("plans")
    i=s.add_parser("issue"); i.add_argument("--plan",default="pro"); i.add_argument("--customer",required=True); i.add_argument("--days",type=int,default=30)
    v=s.add_parser("verify"); v.add_argument("key")
    c=s.add_parser("commission"); c.add_argument("--sales",type=float,required=True); c.add_argument("--rate",type=float,default=0.30)
    a=p.parse_args()
    if a.cmd=="plans": print(json.dumps(PLANS,ensure_ascii=False,indent=2))
    elif a.cmd=="issue": print(issue(a.plan,a.customer,a.days))
    elif a.cmd=="verify": print(json.dumps(verify(a.key),ensure_ascii=False,indent=2))
    elif a.cmd=="commission": print(json.dumps(commission(a.sales,a.rate),ensure_ascii=False))
    else: p.print_help()
