import json, time, os
os.makedirs("runtime/assurance",exist_ok=True)
while True:
    json.dump({"assurance_status":"active","timestamp":time.time()},open("runtime/assurance/latest_assurance.json","w"))
    time.sleep(300)
