from typing import Any

ORDERS = {
 "A123":{"order_id":"A123","status":"Shipped","city":"Chennai","estimated_delivery":"2026-12-02","amount":2499},
 "A124":{"order_id":"A124","status":"Processing","city":"Bengaluru","estimated_delivery":"2026-12-07","amount":1299},
 "A125":{"order_id":"A125","status":"Delivered","city":"Coimbatore","estimated_delivery":"2026-11-28","amount":899},
 "A126":{"order_id":"A126","status":"Out for Delivery","city":"Mumbai","estimated_delivery":"2026-12-04","amount":3499},
 "A127":{"order_id":"A127","status":"Cancelled","city":"Delhi","estimated_delivery":None,"amount":1599},
 "A128":{"order_id":"A128","status":"Delivered","city":"Hyderabad","estimated_delivery":"2026-11-25","amount":2199},
 "A129":{"order_id":"A129","status":"Processing","city":"Pune","estimated_delivery":"2026-12-09","amount":599},
}
REFUNDS = {"A123":False,"A124":False,"A125":True,"A126":False,"A127":True,"A128":True,"A129":False}

def lookup_order_status(order_id: str) -> dict[str, Any]:
    key=str(order_id).strip().upper()
    return {"success":True,"order":ORDERS[key]} if key in ORDERS else {"success":False,"message":f"Order {key} not found."}

def classify_ticket_category(text: str) -> dict[str, Any]:
    s=(text or "").lower()
    rules={"billing":["refund","payment","charged","billing","invoice","money back","cancel"],
           "shipping":["delivery","shipped","tracking","courier","package","parcel","not arrived","late"],
           "bug":["error","bug","crash","not working","broken","login","glitch"]}
    scores={k:sum(x in s for x in v) for k,v in rules.items()}
    category=max(scores,key=scores.get)
    if scores[category]==0: category="other"
    return {"success":True,"category":category,"keyword_scores":scores}

def check_refund_eligibility(order_id: str) -> dict[str, Any]:
    key=str(order_id).strip().upper()
    if key not in ORDERS: return {"success":False,"eligible":False,"message":f"Order {key} not found."}
    eligible=REFUNDS.get(key,False)
    return {"success":True,"order_id":key,"eligible":eligible,
            "message":"Eligible for refund review." if eligible else "Not eligible under the sample rules.",
            "note":"Demo rule only; no real refund is performed."}

TOOL_DEFINITIONS=[
 {"type":"function","function":{"name":"lookup_order_status","description":"Look up order status and delivery details. Use for shipping tickets and for refund tickets when an order ID exists.","parameters":{"type":"object","properties":{"order_id":{"type":"string"}},"required":["order_id"]}}},
 {"type":"function","function":{"name":"classify_ticket_category","description":"Classify ticket text as billing, shipping, bug, or other. Call for every ticket.","parameters":{"type":"object","properties":{"text":{"type":"string"}},"required":["text"]}}},
 {"type":"function","function":{"name":"check_refund_eligibility","description":"Check sample refund eligibility. For refund requests call this AND lookup_order_status before replying.","parameters":{"type":"object","properties":{"order_id":{"type":"string"}},"required":["order_id"]}}},
]
def execute_tool(name, arguments):
    funcs={"lookup_order_status":lookup_order_status,"classify_ticket_category":classify_ticket_category,"check_refund_eligibility":check_refund_eligibility}
    if name not in funcs: return {"success":False,"error":f"Unknown tool: {name}"}
    return funcs[name](**arguments)
