# TicketPilot — Multi-Tool Triage Agent

Week 2 extension of the TicketPilot project for the SkillMe Remote AI Engineer Internship.

## Features
- 12 fictional support tickets in `tickets.json`
- Three tools: `lookup_order_status`, `classify_ticket_category`, `check_refund_eligibility`
- Multi-turn Groq tool-calling loop
- Five-round safety cap with warning and human-review fallback
- Console logs for tool calls, arguments, and results
- Streamlit UI for one ticket or all 12 tickets
- Tests for tool behavior and safety-cap handling

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Put your Groq key in `.env`:
```env
GROQ_API_KEY=your_actual_key
GROQ_MODEL=openai/gpt-oss-20b
```
Never commit `.env`; it is excluded by `.gitignore`.

## Run
```powershell
python run.py
```
or:
```powershell
streamlit run app.py
```

## Agent loop
The model receives a ticket and tool definitions. It can request tools; Python executes each tool and returns the result to the model. The loop continues until a final answer arrives or five tool-call rounds are reached. Refund tickets are instructed to call both order lookup and refund eligibility before drafting a response.

## Test
```powershell
pytest -q
```
The safety-cap test uses a fake client and does not require an API key.

## Important
All ticket, order, and refund data are fictional. Refund eligibility is a demonstration rule only; no real refund or payment action occurs.
