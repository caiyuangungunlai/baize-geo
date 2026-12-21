import sys;sys.path.insert(0,'.')
from baize_geo import audit_text,gen
def test_audit(): assert audit_text('<title>abcde</title>')['score']>=10
def test_gen():
 l,r,s,p=gen('白泽','AI','https://example.com',[('q','a')]); assert 'llms' not in l or '白泽' in l; assert 'GPTBot' in r; assert 'FAQPage' in s
