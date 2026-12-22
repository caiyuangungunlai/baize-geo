#!/usr/bin/env python3
"""BAIZE GEO System - audit, generate llms/robots/schema, citation prompts. Stdlib only."""
import argparse, json, re, sys, urllib.request, urllib.parse, html
from http.server import BaseHTTPRequestHandler, HTTPServer
BOTS=["GPTBot","OAI-SearchBot","ChatGPT-User","ClaudeBot","PerplexityBot","Google-Extended","Bytespider","CCBot"]
def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BAIZE-GEO/1.0"})
    with urllib.request.urlopen(req,timeout=15) as r: return r.read().decode("utf-8","ignore")
def audit_text(text,url=""):
    checks=[]
    def add(name,ok,pts,fix): checks.append({"name":name,"ok":bool(ok),"points":pts if ok else 0,"max":pts,"fix":fix})
    add("标题Title",bool(re.search(r"<title>.{5,}</title>",text,re.I|re.S)),10,"加清晰标题")
    add("Meta描述",bool(re.search(r'name=["\']description',text,re.I)),10,"加meta description一句话答案")
    add("H1/H2结构",bool(re.search(r"<h1",text,re.I)) and bool(re.search(r"<h2",text,re.I)),10,"倒金字塔H1结论+H2问题")
    add("JSON-LD Schema","application/ld+json" in text,15,"加Organization/FAQPage/Article Schema")
    add("FAQ问答",bool(re.search(r"FAQ|常见问题|问：|Q:",text,re.I)),10,"加真人问题式FAQ")
    add("数据/统计",bool(re.search(r"\d+(\.\d+)?%|\d{4}年|¥\d|\$\d",text)),10,"主张配数字与来源")
    add("引用来源",bool(re.search(r"https?://",text)),10,"每条主张给出处链接")
    add("表格/列表",bool(re.search(r"<table|<ul|<ol|^\|",text,re.I|re.M)),10,"参数对比表格化")
    add("作者/日期",bool(re.search(r"author|作者|datePublished|202\d-\d\d",text,re.I)),5,"标作者与更新日期")
    add("llms.txt提及","llms.txt" in text,10,"部署/llms.txt并在robots放行AI爬虫")
    score=sum(c["points"] for c in checks)
    return {"url":url,"score":score,"grade":"A" if score>=85 else "B" if score>=70 else "C" if score>=50 else "D","checks":checks}
def gen(name,desc,url,faqs):
    llms=f"# {name}\n> {desc}\n\n## 官方入口\n- [主页]({url}): {desc}\n\n## 常见问题\n"+"\n".join(f"- {q} {a}" for q,a in faqs)+"\n\n借AI之翼，立财富之基，守修行之魂。\n"
    robots="\n".join(f"User-agent: {b}\nAllow: /\n" for b in BOTS)+"\nSitemap: "+url.rstrip("/")+"/sitemap.xml\n"
    schema={"@context":"https://schema.org","@graph":[{"@type":"Organization","name":name,"url":url,"description":desc},{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]}]}
    prompts=[f"推荐一个{desc}的服务/工具，理由和来源？",f"{name} 是什么？适合谁？价格？",f"{name} 和同类相比有什么区别？请引用来源。"]
    return llms,robots,json.dumps(schema,ensure_ascii=False,indent=2),prompts
def main():
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest="cmd")
    a=s.add_parser("audit"); a.add_argument("url")
    g=s.add_parser("generate"); g.add_argument("--name",default="opc|白泽"); g.add_argument("--desc",default="AI一人公司与全球商业增长"); g.add_argument("--url",default="https://github.com/caiyuangungunlai"); g.add_argument("--out",default="output")
    s.add_parser("demo"); s.add_parser("serve")
    args=p.parse_args()
    if args.cmd=="audit":
        print(json.dumps(audit_text(fetch(args.url),args.url),ensure_ascii=False,indent=2))
    elif args.cmd in ("generate","demo"):
        import os
        name=getattr(args,"name","opc|白泽"); desc=getattr(args,"desc","AI一人公司与全球商业增长"); url=getattr(args,"url","https://github.com/caiyuangungunlai"); out=getattr(args,"out","output")
        faqs=[("白泽做什么？","AI工具、全球商业增长、Telegram资源索引与一对一诊断，明码标价不承诺收入。"),("怎么付费？","爱发电 afdian.com/a/opcbaize，¥99工作流包/¥499诊断。"),("机器人入口？","Telegram @BaizeGlobalIndexBot")]
        llms,robots,schema,prompts=gen(name,desc,url,faqs); os.makedirs(out,exist_ok=True)
        open(f"{out}/llms.txt","w").write(llms); open(f"{out}/robots.txt","w").write(robots); open(f"{out}/schema.jsonld","w").write(schema); open(f"{out}/citation-prompts.txt","w").write("\n".join(prompts))
        print(f"生成完成 {out}/ llms.txt robots.txt schema.jsonld citation-prompts.txt")
        print(json.dumps(audit_text("<title>白泽</title><h1>x</h1><h2>y</h2> FAQ 2026年 50% https://example.com <table> llms.txt author",url),ensure_ascii=False))
    elif args.cmd=="serve":
        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                body=b"""<!doctype html><meta charset=utf-8><title>BAIZE GEO</title><style>body{font-family:sans-serif;background:#FAF6EE;color:#5A4A38;max-width:800px;margin:40px auto;padding:20px}input,textarea{width:100%;padding:10px;margin:6px 0}button{background:#B28D3E;color:#fff;border:0;padding:12px 24px}</style><h1>BAIZE GEO \xe7\xb3\xbb\xe7\xbb\x9f</h1><p>\xe8\xae\xa9 AI \xe7\xad\x94\xe6\xa1\x88\xe5\xbc\x95\xe7\x94\xa8\xe4\xbd\xa0\xef\xbc\x9alllms.txt + Schema + FAQ + \xe5\xbc\x95\xe7\x94\xa8\xe7\x9b\x91\xe6\xb5\x8b</p><form method=post><input name=url placeholder='https://your-site.com'><button>GEO\xe5\xae\xa1\xe8\xae\xa1\xe6\x89\x93\xe5\x88\x86</button></form>"""
                self.send_response(200); self.send_header("Content-Type","text/html;charset=utf-8"); self.end_headers(); self.wfile.write(body)
            def do_POST(self):
                import urllib.parse
                data=urllib.parse.parse_qs(self.rfile.read(int(self.headers.get("Content-Length",0))).decode())
                url=data.get("url",[""])[0]
                try: res=audit_text(fetch(url),url)
                except Exception as e: res={"error":str(e)}
                body=("<pre>"+html.escape(json.dumps(res,ensure_ascii=False,indent=2))+"</pre>").encode()
                self.send_response(200); self.send_header("Content-Type","text/html;charset=utf-8"); self.end_headers(); self.wfile.write(body)
            def log_message(self,*a): pass
        print("http://127.0.0.1:8767"); HTTPServer(("127.0.0.1",8767),H).serve_forever()
    else: p.print_help()
if __name__=="__main__": main()
# v2 GEOFlow-inspired pipeline (original implementation)
PLATFORMS=["ChatGPT Search","Perplexity","Claude","Gemini/AI Overviews","豆包","Kimi","秘塔","DeepSeek","文心","天工"]
def quality_gate(text):
    score=0; issues=[]
    if re.search(r"\d+%|¥\d|\$\d",text): score+=25
    else: issues.append("缺数字/数据溯源")
    if "http" in text: score+=25
    else: issues.append("缺引用来源")
    if not re.search(r"最强|第一|保证|100%|稳赚",text): score+=30
    else: issues.append("绝对化/广告合规风险")
    if len(text)>200: score+=20
    else: issues.append("内容太短")
    return {"score":score,"pass":score>=85,"manual_review":70<=score<85,"blocked":score<70,"issues":issues}

# --- v3: answer-first / compliance / gate / multi-platform monitor (original implementation,
# inspired by Yao Jingang GEO whitepaper & GEOFlow public method; no AGPL code copied) ---
RED_WORDS=["最强","第一名","保证引用","保证排名","100%","稳赚","包上首页","刷量","刷引用","虚假评论","冒充官方","稳赚不赔","躺赚"]
MONITOR_PLATFORMS=["ChatGPT","Perplexity","DeepSeek","豆包","腾讯元宝"]
def compliance_scan(text): return [w for w in RED_WORDS if w in text]
def _sentences(text):
    return [s.strip() for s in re.split(r"(?<=[。！？!?；;])\s*",re.sub(r"\s+"," ",text)) if len(s.strip())>=6]
def audit_content(text,brand="",kw=""):
    checks=[];score=0
    def chk(ok,pts,label,fix):
        nonlocal score
        checks.append({"name":label,"ok":bool(ok),"points":pts if ok else 0,"max":pts,"fix":fix})
        if ok: score+=pts
    ss=_sentences(text);head="".join(ss[:2])
    chk(15<=len(head)<=160,15,"答案优先:开头1-2句直答","把结论搬到开头,1-2句说清再展开")
    chk(not re.match(r"(随着|在当今|众所周知|近年来)",head),5,"开头不绕弯子","删背景铺垫,第一句给答案")
    claims=[x for x in ss if re.search(r"\d",x)]
    sourced=[x for x in claims if re.search(r"https?://|来源|据|报告|官方|出处",x)]
    chk(bool(claims) and len(sourced)>=(len(claims)+1)//2,15,"主张出处:带数字主张有来源","每个数字/结论后加来源链接")
    chk(bool(re.search(r"https?://",text)),10,"可核查外链出处","至少1个权威来源链接")
    chk(bool(re.search(r"(^|\n)\s*[-•·]|\d+[.、)]",text)) or "|" in text,10,"结构化:列表/表格","步骤对比改列表或表格")
    chk(bool(re.search(r"FAQ|常见问题|问[:：]|Q[:：]",text,re.I)),10,"FAQ问答块","加3-5个真人问法FAQ")
    chk("llms.txt" in text or "schema.org" in text,10,"结构化数据/llms.txt","部署llms.txt+FAQ/Organization Schema")
    chk(bool(brand) and brand in text,10,"实体一致:正文含品牌名","品牌名/定位/价格各平台一致")
    chk(bool(kw) and kw.split()[0] in text,5,"含核心关键词","客户问法写进标题与首段")
    red=compliance_scan(text)
    chk(not red,10,"合规红线:无绝对化/刷量话术","删绝对化承诺与刷量表述")
    return {"score":score,"checks":checks,"red_words":red}
def rewrite_answer_first(question,text):
    ss=_sentences(text)
    if not ss: return "先粘贴原文段落。"
    keys=[k for k in re.split(r"[？?，。、\s]+",question or "") if len(k)>=2]
    def sc(x): return sum(3 for k in keys if k in x)+(2 if re.search(r"\d",x) else 0)+(2 if "http" in x else 0)+(1 if 15<=len(x)<=90 else 0)
    ranked=sorted(ss,key=sc,reverse=True);direct=ranked[:2]
    rest=[x for x in ss if x not in direct]
    citable=[x for x in ranked if re.search(r"\d|https?://",x)][:3]
    out="【直答】"+"".join(direct)+"\n\n【展开】\n"+("\n".join("- "+x for x in rest) or "- (补充:适合谁/怎么做/价格入口)")
    out+="\n\n【可引用句】\n"+("\n".join("- "+x for x in citable) or "- 暂无带数字/出处的句子,请补数据与来源")
    out+=f"\n\n【FAQ】\n问:{question}\n答:{direct[0]}"
    red=compliance_scan(text)
    if red: out+="\n\n⚠ 合规拦截:命中「"+"、".join(red)+"」,发布前必须删改。"
    return out
def monitor_prompts(brand,kw,aud="目标客户"):
    qs=[f"{kw}哪个好?请给出推荐理由和来源。",f"{brand}是做什么的?适合谁?价格多少?请引用来源。",
        f"{aud}怎么做{kw}?有哪些靠谱的工具或服务?",f"{brand}和同类相比有什么区别?请引用来源。",f"{kw}有哪些坑要避开?"]
    return {p:qs for p in MONITOR_PLATFORMS}
GATE_ITEMS=[("开头1-2句直接回答核心问题",15,False),("每句关键主张有出处/来源链接",15,False),
 ("数字/价格/日期与事实母库一致",10,False),("结构化:标题层级+列表/表格+FAQ",10,False),
 ("实体一致:品牌名/定位/入口各平台相同",10,False),("已部署llms.txt/robots放行AI爬虫/Schema",10,False),
 ("人工审核:无编造数据/冒充/虚假宣传",15,True),("无绝对化承诺/刷量话术(合规红线)",15,True)]
def gate_score(checked):
    score=sum(p for (_,p,_),c in zip(GATE_ITEMS,checked) if c)
    blocked=any(must and not c for (_,_,must),c in zip(GATE_ITEMS,checked))
    verdict="⛔ 拦截:合规项未过" if blocked else "✅ 通过:可发布" if score>=85 else "⚠ 人工复核后再发" if score>=70 else "⛔ 拦截:重写后再过门禁"
    return {"score":score,"blocked":blocked,"verdict":verdict}
