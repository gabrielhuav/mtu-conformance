"""Build one offline HTML file from the same four-tape simulator."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parent
def read(name):
    return (root/name).read_text(encoding="utf8")
s=read("index.html")
assert s.count('href="screen.css"')==1 and s.count("</body>")==1
s=s.replace('<link rel="stylesheet" href="screen.css">',"<style>\n"+read("screen.css")+"\n</style>")
scripts=[]
for name in ("model.js","engine.js","app.js"):
    tag=f'<script defer src="{name}"></script>'
    assert s.count(tag)==1 and "</script" not in read(name).lower()
    s=s.replace(tag,"")
    scripts.append("<script>\n"+read(name)+"\n</script>")
s=s.replace("</body>","\n".join(scripts)+"\n</body>")
data=("\n".join(l.rstrip() for l in s.splitlines())+"\n").encode("utf8")
outfile=root/"MTU.html"
if "--check" in sys.argv:
    assert outfile.read_bytes()==data
else:
    outfile.write_bytes(data)
