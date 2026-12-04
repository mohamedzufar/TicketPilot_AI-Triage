import json, os
from groq import Groq
from tools import TOOL_DEFINITIONS, execute_tool

SYSTEM_PROMPT = """You are TicketPilot, a customer-support triage agent.
Read the ticket, gather facts using tools, then draft a short customer-ready reply.
Call classify_ticket_category for EVERY ticket.
For shipping/delivery/tracking tickets, call lookup_order_status if an order ID exists.
For ANY refund/cancellation refund request, ALWAYS call BOTH lookup_order_status and check_refund_eligibility when an order ID exists. Do not reply about refund eligibility until both results are available.
Never invent order details or claim a refund was issued. If order ID is missing or not found, say so. Recommend human review when information is insufficient.
Return final response as valid JSON with keys: category (billing|shipping|bug|other), reply (string), needs_human (boolean)."""

MAX_TOOL_ROUNDS=5

def run_ticket_agent(ticket, client=None, model=None, max_tool_rounds=MAX_TOOL_ROUNDS):
    if client is None:
        key=os.getenv("GROQ_API_KEY","").strip()
        if not key: raise RuntimeError("GROQ_API_KEY is missing. Add it to .env.")
        client=Groq(api_key=key)
    model=model or os.getenv("GROQ_MODEL","openai/gpt-oss-20b")
    messages=[{"role":"system","content":SYSTEM_PROMPT},
              {"role":"user","content":"Triage this ticket:\n"+json.dumps(ticket,ensure_ascii=False)}]
    called=[]; rounds=0
    while True:
        response=client.chat.completions.create(model=model,messages=messages,tools=TOOL_DEFINITIONS,tool_choice="auto",temperature=0.1)
        msg=response.choices[0].message
        calls=msg.tool_calls or []
        if not calls:
            raw=(msg.content or "").strip().replace("```json","").replace("```","").strip()
            try: result=json.loads(raw)
            except Exception: result={"category":"other","reply":raw or "Please route this ticket for review.","needs_human":True}
            result.update({"tools_called":called,"tool_rounds":rounds,"safety_cap_hit":False})
            return result
        if rounds >= max_tool_rounds:
            warning=f"WARNING: safety cap reached after {max_tool_rounds} tool-call rounds."
            print(warning)
            return {"category":"other","reply":"A support specialist will review your request.","needs_human":True,
                    "tools_called":called,"tool_rounds":rounds,"safety_cap_hit":True,"warning":warning}
        messages.append({"role":"assistant","content":msg.content or "",
                         "tool_calls":[{"id":c.id,"type":"function","function":{"name":c.function.name,"arguments":c.function.arguments}} for c in calls]})
        rounds += 1
        for call in calls:
            name=call.function.name
            try:
                args=json.loads(call.function.arguments or "{}")
                print(f"[TOOL CALL] {name} {args}")
                result=execute_tool(name,args)
            except Exception as exc: result={"success":False,"error":str(exc)}
            print(f"[TOOL RESULT] {result}")
            called.append(name)
            messages.append({"role":"tool","tool_call_id":call.id,"content":json.dumps(result,ensure_ascii=False)})
