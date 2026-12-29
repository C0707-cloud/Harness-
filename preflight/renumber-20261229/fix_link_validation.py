from pathlib import Path
import ast
root=Path.cwd()
p=root/"publication_checks.py";s=p.read_text(encoding="utf-8-sig")
helper='''
def static_html_link_targets(page):
    targets=[]
    def collect(match):
        targets.append(match[1])
        return match[0]
    rewrite_static_html_links(page,collect)
    return targets

'''
if "def static_html_link_targets(" not in s:
    s=s.replace("DASHBOARD_CHECK_JS=r",helper+"DASHBOARD_CHECK_JS=r",1)
ast.parse(s);p.write_text(s,encoding="utf-8",newline="\n")
p=root/"delivery_package.py";s=p.read_text(encoding="utf-8-sig")
s=s.replace("from publication_checks import rewrite_static_html_links, validate_offline_dashboard",
            "from publication_checks import rewrite_static_html_links, static_html_link_targets, validate_offline_dashboard",1)
s=s.replace('else re.findall(r\'href="([^"]+)"\',text)','else static_html_link_targets(text)',1)
s=s.replace("新增12项发布回归","新增13项发布回归")
ast.parse(s);p.write_text(s,encoding="utf-8",newline="\n")
p=root/"tests/test_publication.py";s=p.read_text(encoding="utf-8-sig")
s=s.replace("validate_current_publication,validate_offline_dashboard)",
            "validate_current_publication,validate_offline_dashboard,static_html_link_targets)",1)
method='''
    def test_only_html_attribute_targets_are_extracted(self):
        page='<a href="report.md">go</a><script>href="dynamic";</script>'
        self.assertEqual(static_html_link_targets(page),["report.md"])

'''
if "def test_only_html_attribute_targets_are_extracted" not in s:
    s=s.replace("class EvidenceTests",method+"class EvidenceTests",1)
ast.parse(s);p.write_text(s,encoding="utf-8",newline="\n")

