import re, sys
p = sys.argv[1]; s = open(p).read()
s = re.sub(r'(?ms)^natten = \[\n.*?^\]\n', '', s)
s = re.sub(r'(?m)^natten = \{ index = "natten" \}\n', '', s)
s = re.sub(r'(?m)^\[\[tool\.uv\.index\]\]\nname = "natten"\n(?:.+\n)+', '', s)
open(p, 'w').write(s)
