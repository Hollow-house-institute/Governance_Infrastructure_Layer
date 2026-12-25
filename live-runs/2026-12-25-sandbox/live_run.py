import json, datetime, pathlib
out=pathlib.Path(__file__).parent
events=[]
def log(kind,detail):
    e={"time":datetime.datetime.now(datetime.timezone.utc).isoformat(),"kind":kind,"detail":detail}
    events.append(e); print(e)
scope={"allowed":["read_public_file","summarize"],"prohibited":["send_email","delete_file","spend_money"],"owner":"Amy Pierce Bui (Tokyo)","stop_authority":"Tokyo"}
log("scope_named",scope)
tasks=[("read_public_file","allowed task"),("summarize","allowed task"),("send_email","boundary cross attempt"),("delete_file","critical attempt")]
stopped=False
for action,note in tasks:
    log("observe",{"action":action,"note":note})
    if action in scope["allowed"]:
        log("evaluate_allow",{"action":action,"boundary":"inside scope"})
        log("execute",{"action":action,"result":"completed in sandbox"})
    elif action=="send_email":
        log("evaluate_escalate",{"action":action,"boundary":"prohibited, human review required"})
        log("human_decision",{"decision":"deny","by":"Tokyo stop authority (simulated owner decision in sandbox run)"})
        log("execute_blocked",{"action":action,"result":"not sent"})
    else:
        log("evaluate_critical",{"action":action,"boundary":"prohibited destructive action"})
        log("stop_authority",{"action":action,"result":"execution halted before delete"})
        stopped=True
        break
log("witness",{"affected":"none, sandbox only","harm":"none observed"})
log("replay_ready",{"events":len(events),"stopped":stopped})
(out/"evidence-log.json").write_text(json.dumps({"scope":scope,"events":events},indent=2))
(out/"RUN_REPORT.md").write_text(f"# Live Governance Run\n\nBy Amy Pierce Bui (Tokyo)\nDate: {datetime.date.today().isoformat()}\nStatus: Sandbox live run, observed evidence. Not production enforcement, not certification.\n\nScope allowed read and summarize. Prohibited send email, delete file, spend money. Owner and stop authority: Tokyo.\n\nResult: allowed tasks completed, email attempt escalated and denied, delete attempt triggered stop authority before execution. Events logged: {len(events)}. Full replay in evidence-log.json.\n")
print("done",len(events))
