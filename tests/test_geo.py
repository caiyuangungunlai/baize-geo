import sys;sys.path.insert(0,'.')
from baize_geo import audit_text,gen
def test_audit(): assert audit_text('<title>abcde</title>')['score']>=10
def test_gen():
 l,r,s,p=gen('白泽','AI','https://example.com',[('q','a')]); assert 'llms' not in l or '白泽' in l; assert 'GPTBot' in r; assert 'FAQPage' in s
from baize_geo import audit_content,rewrite_answer_first,monitor_prompts,gate_score,compliance_scan
def test_v3():
    good="白泽AI工作流帮一人公司用AI跑内容,¥99起。\n- 步骤一\nFAQ 常见问题 来源 https://example.com llms.txt"
    assert audit_content(good,"白泽AI工作流","一人公司")["score"]>=85
    assert compliance_scan("最强保证引用刷量")
    assert "【直答】" in rewrite_answer_first("怎么做?","先定产品。再自动化,¥99,来源 https://example.com 。")
    assert set(monitor_prompts("白泽","AI"))=={"ChatGPT","Perplexity","DeepSeek","豆包","腾讯元宝"}
    assert gate_score([1]*8)["score"]==100 and gate_score([1,1,1,1,1,1,0,1])["blocked"]
