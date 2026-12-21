import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["BAIZE_ADMIN_DB"]=tempfile.mktemp(suffix=".db")
os.environ["BAIZE_LICENSE_SECRET"]="test-license-secret-123"
import baize_admin as A
def test_order_flow():
    A.add_customer("品牌甲"); A.add_reseller("分销甲")
    o=A.create_order("品牌甲","pro","分销甲")
    assert o["amount"]==99 and o["commission"]==29.7 and o["order_no"].startswith("BZGEO-")
    r=A.confirm_order(o["order_no"]); assert r["license"].startswith("BAIZE-PRO-")
    s=A.stats(); assert s["revenue_confirmed_cny"]==99 and s["commission_due_cny"]==29.7
    try:
        A.confirm_order(o["order_no"]); assert False
    except ValueError: pass
if __name__=="__main__":
    test_order_flow(); print("admin tests ok")
