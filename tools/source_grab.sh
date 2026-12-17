#!/bin/bash
# source_grab.sh URL "mot1|mot2" -> code HTTP + phrases de la page contenant ces mots (N=12 lignes max)
u="$1"; shift; pat="$*"
curl -sSL --max-time 25 -A "Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0" -H "Accept-Language: fr" -w "\nHTTP %{http_code}\n" "$u" \
 | python3 -c "
import sys,re,html
t=sys.stdin.buffer.read().decode('utf-8','replace'); code=t.strip().splitlines()[-1]
t=html.unescape(re.sub(r'(?s)<(script|style).*?</\1>',' ',t)); t=re.sub(r'<[^>]+>',' ',t); t=re.sub(r'\s+',' ',t)
print(code, len(t))
for s in re.split(r'(?<=[.!?])\s', t):
    if re.search(sys.argv[1], s, re.I) and len(s)<400: print('-', s.strip())
" "$pat" | head -${N:-12}
