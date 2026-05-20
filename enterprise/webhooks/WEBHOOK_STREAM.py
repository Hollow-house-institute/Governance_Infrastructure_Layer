import json, sys, urllib.request, os
url=os.getenv("HHI_WEBHOOK_URL","")
for line in sys.stdin:
    if url: urllib.request.urlopen(urllib.request.Request(url,data=line.encode(),headers={"Content-Type":"application/json"}))
    else: print(json.dumps({"webhook_ready":False,"event":json.loads(line)}))
