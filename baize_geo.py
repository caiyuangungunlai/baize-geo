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
