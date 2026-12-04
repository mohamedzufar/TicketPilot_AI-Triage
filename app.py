import json
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from agent import run_ticket_agent
load_dotenv()
st.set_page_config(page_title="TicketPilot | AI Triage",page_icon="🎫",layout="wide")
st.title("TicketPilot")
st.caption("Multi-Tool Support Ticket Triage Agent | SkillMe AI Engineering Internship")
tickets=json.loads(Path("tickets.json").read_text(encoding="utf-8"))
a,b=st.columns([1,1.5])
with a:
    st.subheader("Support tickets")
    ticket=st.selectbox("Select a ticket",tickets,format_func=lambda x:f"{x['ticket_id']} — {x['subject']}")
    st.write(ticket["body"])
    st.caption(f"Customer: {ticket['customer_email']} · Order: {ticket['order_id'] or 'Not provided'}")
    run=st.button("Run AI triage",type="primary",use_container_width=True)
with b:
    st.subheader("Agent result")
    if run:
        with st.spinner("Agent is reasoning and calling tools..."):
            try: st.session_state["result"]=run_ticket_agent(ticket)
            except Exception as e: st.error(str(e))
    result=st.session_state.get("result")
    if result:
        st.metric("Suggested category",str(result.get("category","other")).upper())
        st.write("**Tools called:**"," → ".join(result.get("tools_called",[])) or "None")
        st.info(result.get("reply",""))
        if result.get("needs_human"): st.warning("Human review recommended.")
        if result.get("safety_cap_hit"): st.error(result.get("warning"))
        st.caption(f"Tool-call rounds: {result.get('tool_rounds',0)}")
st.divider()
if st.button("Process all 12 tickets"):
    results=[]
    bar=st.progress(0)
    for i,t in enumerate(tickets):
        try: r=run_ticket_agent(t)
        except Exception as e: r={"category":"error","reply":str(e),"tools_called":[]}
        results.append({"ticket_id":t["ticket_id"],"subject":t["subject"],**r})
        bar.progress((i+1)/len(tickets))
    st.session_state["batch"]=results
if st.session_state.get("batch"):
    st.dataframe([{"Ticket":r["ticket_id"],"Subject":r["subject"],"Category":r.get("category"),"Tools":", ".join(r.get("tools_called",[]))} for r in st.session_state["batch"]],use_container_width=True)
    st.download_button("Download results JSON",json.dumps(st.session_state["batch"],indent=2),"triage_results.json")
