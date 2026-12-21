#!/usr/bin/env python3
"""BAIZE GEO 后台: 客户/授权/分销/佣金看板。零配置 stdlib + SQLite。
启动: BAIZE_ADMIN_KEY=20位以上口令 BAIZE_LICENSE_SECRET=16位以上密钥 python3 baize_admin.py serve
打开 http://127.0.0.1:8769/admin 登录看数据。数据库 baize_admin.db 只存本机,不上GitHub。"""
import argparse, hashlib, hmac, html, json, os, secrets, sqlite3, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from baize_license import PLANS, issue as issue_license, commission as calc_commission

DB = os.environ.get("BAIZE_ADMIN_DB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "baize_admin.db"))
def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.executescript("""
    CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, name TEXT, contact TEXT, plan TEXT, created INTEGER);
    CREATE TABLE IF NOT EXISTS licenses(id INTEGER PRIMARY KEY, customer TEXT, plan TEXT, code TEXT, days INTEGER, issued INTEGER, exp INTEGER, status TEXT DEFAULT 'active');
    CREATE TABLE IF NOT EXISTS resellers(id INTEGER PRIMARY KEY, name TEXT, contact TEXT, rate REAL DEFAULT 0.30, created INTEGER);
    CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, order_no TEXT UNIQUE, customer TEXT, plan TEXT, amount REAL, reseller TEXT, commission REAL, status TEXT DEFAULT 'pending', created INTEGER, paid_at INTEGER);
    """); return c
def now(): return int(time.time())
def add_customer(name, contact="", plan="pro"):
    c=db(); c.execute("INSERT INTO customers(name,contact,plan,created) VALUES(?,?,?,?)",(name,contact,plan,now())); c.commit(); return c.execute("SELECT last_insert_rowid()").fetchone()[0]
def add_reseller(name, contact="", rate=0.30):
    c=db(); c.execute("INSERT INTO resellers(name,contact,rate,created) VALUES(?,?,?,?)",(name,contact,rate,now())); c.commit(); return c.execute("SELECT last_insert_rowid()").fetchone()[0]
def create_order(customer, plan, reseller=""):
    if plan not in PLANS: raise ValueError(f"plan可选 {list(PLANS)}")
    amount = PLANS[plan]["price_cny"]; rate = 0.30; comm = 0.0
    c=db()
    if reseller:
        r=c.execute("SELECT rate FROM resellers WHERE name=?",(reseller,)).fetchone()
        if r: rate=r["rate"]
        comm=calc_commission(amount,rate)["commission"]
    order_no="BZGEO-"+secrets.token_hex(4).upper()
    c.execute("INSERT INTO orders(order_no,customer,plan,amount,reseller,commission,status,created) VALUES(?,?,?,?,?,?,?,?)",
              (order_no,customer,plan,amount,reseller,comm,"pending",now())); c.commit()
    return {"order_no":order_no,"customer":customer,"plan":plan,"amount":amount,"reseller":reseller,"commission":comm,
            "pay":"https://afdian.com/a/opcbaize","pay_note":f"付款备注填订单号 {order_no} + 档位 {plan},截图私信核验后开通"}
def confirm_order(order_no, days=30):
    """核验付款截图后调用: 订单转paid并自动发授权码。"""
    c=db(); o=c.execute("SELECT * FROM orders WHERE order_no=?",(order_no,)).fetchone()
    if not o: raise ValueError("订单不存在")
    if o["status"]=="paid": raise ValueError("订单已开通,不能重复")
    code=issue_license(o["plan"],o["customer"],days)
    c.execute("UPDATE orders SET status='paid',paid_at=? WHERE order_no=?",(now(),order_no))
    c.execute("INSERT INTO licenses(customer,plan,code,days,issued,exp) VALUES(?,?,?,?,?,?)",
              (o["customer"],o["plan"],code,days,now(),now()+days*86400)); c.commit()
    return {"order_no":order_no,"license":code,"plan":o["plan"],"customer":o["customer"]}
def stats():
    c=db()
    q=lambda s: c.execute(s).fetchone()[0] or 0
    return {"customers":q("SELECT COUNT(*) FROM customers"),"licenses_active":q("SELECT COUNT(*) FROM licenses WHERE status='active'"),
      "resellers":q("SELECT COUNT(*) FROM resellers"),"orders_pending":q("SELECT COUNT(*) FROM orders WHERE status='pending'"),
      "orders_paid":q("SELECT COUNT(*) FROM orders WHERE status='paid'"),
      "revenue_confirmed_cny":q("SELECT COALESCE(SUM(amount),0) FROM orders WHERE status='paid'"),
      "commission_due_cny":round(q("SELECT COALESCE(SUM(commission),0) FROM orders WHERE status='paid'"),2)}
def rows(table,limit=50):
    return [dict(r) for r in db().execute(f"SELECT * FROM {table} ORDER BY id DESC LIMIT ?",(limit,))]

def _key():
    k=os.environ.get("BAIZE_ADMIN_KEY","")
    if len(k)<16: raise SystemExit("先设 BAIZE_ADMIN_KEY(>=16位,只放环境变量)")
    return k
def _cookie_ok(v):
    try:
        exp,sig=v.rsplit(".",1)
        good=hmac.new(_key().encode(),exp.encode(),hashlib.sha256).hexdigest()
        return int(exp)>now() and hmac.compare_digest(sig,good)
    except Exception: return False
def _make_cookie():
    exp=str(now()+8*3600); sig=hmac.new(_key().encode(),exp.encode(),hashlib.sha256).hexdigest()
    return f"{exp}.{sig}"

class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send_html(self,body,code=200,extra=None):
        b=body.encode(); self.send_response(code)
        self.send_header("Content-Type","text/html;charset=utf-8"); self.send_header("Content-Length",str(len(b)))
        self.send_header("X-Content-Type-Options","nosniff"); self.send_header("X-Frame-Options","DENY")
        for k,v in (extra or {}).items(): self.send_header(k,v)
        self.end_headers(); self.wfile.write(b)
    def authed(self):
        for part in (self.headers.get("Cookie") or "").split(";"):
            if part.strip().startswith("baize_admin="): return _cookie_ok(part.strip()[12:])
        return False
    def do_GET(self):
        p=urlparse(self.path).path
        if p in ("/","/admin"):
            if not self.authed():
                return self.send_html("<meta charset=utf-8><h2>BAIZE GEO 后台登录</h2><form method=post action=/login><input type=password name=key placeholder=后台口令><button>登录</button></form>")
            s=stats(); e=html.escape
            cards="".join(f"<div class=card><b>{e(str(v))}</b><span>{e(k)}</span></div>" for k,v in
                [("客户",s["customers"]),("有效授权",s["licenses_active"]),("分销商",s["resellers"]),("待付款订单",s["orders_pending"]),
                 ("已付款订单",s["orders_paid"]),("已核验收入¥",s["revenue_confirmed_cny"]),("应付佣金¥",s["commission_due_cny"])])
            def table(title,data,cols):
                if not data: return f"<h3>{title}</h3><p>暂无</p>"
                head="".join(f"<th>{e(c)}</th>" for c in cols)
                body="".join("<tr>"+"".join(f"<td>{e(str(r.get(c,'')))}</td>" for c in cols)+"</tr>" for r in data)
                return f"<h3>{title}</h3><table border=1 cellspacing=0 cellpadding=6><tr>{head}</tr>{body}</table>"
            page=f"""<meta charset=utf-8><title>BAIZE GEO 后台</title>
            <style>body{{font-family:sans-serif;background:#FAF6EE;color:#2B2620;padding:20px}}.card{{display:inline-block;background:#fff;border:1px solid #e5d9bd;border-radius:12px;padding:14px 18px;margin:6px}}.card b{{display:block;font-size:26px;color:#B28D3E}}</style>
            <h1>BAIZE GEO 数据后台</h1><p>借AI之翼，立财富之基，守修行之魂。收入只算已核验订单。</p>{cards}
            <h3>新建订单(生成付款备注订单号)</h3><form method=post action=/order>客户<input name=customer required>
            档位<select name=plan>{''.join(f'<option>{p}</option>' for p in PLANS)}</select>分销商<input name=reseller><button>建单</button></form>
            <h3>核验付款开通(收到截图后)</h3><form method=post action=/confirm>订单号<input name=order_no required><button>开通发授权码</button></form>
            <h3>加客户/分销商</h3><form method=post action=/customer>客户名<input name=name required>联系<input name=contact><button>加客户</button></form>
            <form method=post action=/reseller>分销商名<input name=name required>联系<input name=contact>佣金率<input name=rate value=0.30><button>加分销商</button></form>
            {table("订单",rows("orders"),["order_no","customer","plan","amount","reseller","commission","status"])}
            {table("授权",rows("licenses"),["customer","plan","days","status"])}
            {table("客户",rows("customers"),["name","contact","plan"])}
            {table("分销商",rows("resellers"),["name","contact","rate"])}"""
            return self.send_html(page)
        return self.send_html("404",404)
    def do_POST(self):
        length=int(self.headers.get("Content-Length") or 0)
        if length>16384: return self.send_html("413",413)
        form={k:v[0] for k,v in parse_qs(self.rfile.read(length).decode()).items()}
        p=urlparse(self.path).path
        if p=="/login":
            if hmac.compare_digest(form.get("key",""),_key()):
                return self.send_html("<meta charset=utf-8>登录成功 <a href=/admin>进后台</a>",extra={"Set-Cookie":f"baize_admin={_make_cookie()}; HttpOnly; SameSite=Strict; Path=/"})
            time.sleep(1); return self.send_html("<meta charset=utf-8>口令不对",403)
        if not self.authed(): return self.send_html("未登录",403)
        try:
            if p=="/order": r=create_order(form["customer"],form.get("plan","pro"),form.get("reseller",""))
            elif p=="/confirm": r=confirm_order(form["order_no"])
            elif p=="/customer": r={"customer_id":add_customer(form["name"],form.get("contact",""))}
            elif p=="/reseller": r={"reseller_id":add_reseller(form["name"],form.get("contact",""),float(form.get("rate",0.30)))}
            else: return self.send_html("404",404)
        except Exception as ex: return self.send_html(f"<meta charset=utf-8>出错:{html.escape(str(ex))} <a href=/admin>返回</a>",400)
        return self.send_html(f"<meta charset=utf-8><pre>{html.escape(json.dumps(r,ensure_ascii=False,indent=2))}</pre><a href=/admin>返回后台</a>")

if __name__=="__main__":
    ap=argparse.ArgumentParser(); s=ap.add_subparsers(dest="cmd")
    s.add_parser("serve"); s.add_parser("stats"); s.add_parser("demo")
    a=ap.parse_args()
    if a.cmd=="stats": print(json.dumps(stats(),ensure_ascii=False,indent=2))
    elif a.cmd=="demo":
        add_customer("演示品牌"); add_reseller("演示分销商"); o=create_order("演示品牌","pro","演示分销商")
        print(json.dumps({"order":o,"confirmed":confirm_order(o["order_no"]),"stats":stats()},ensure_ascii=False,indent=2))
    else:
        _key(); print("BAIZE GEO 后台 http://127.0.0.1:8769/admin")
        ThreadingHTTPServer(("127.0.0.1",8769),H).serve_forever()
