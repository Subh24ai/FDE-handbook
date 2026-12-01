import json, numpy as np
from llama_cpp import Llama
M = "../models/qwen2.5-3b-instruct-q4_k_m.gguf"
TYPES = {"extract": "pull fields from documents/images into structured data",
 "answer": "answer questions from the company's documents (RAG)",
 "draft": "write or draft text (emails, replies, summaries) for a human to review",
 "classify": "sort or route items into categories",
 "analyse_data": "answer questions about numbers in databases or spreadsheets",
 "automate_action": "take actions in other systems (update, send, book, pay)",
 "voice": "handle phone calls or speech",
 "forecast_ml": "predict numbers or detect anomalies from historical data (classic ML, not an LLM)",
 "not_ai": "a process, rule, form or integration fix where AI isn't needed"}
# Fictional logistics client 'Godavari Freight'; labels by the author
R = [("Our clerks retype consignment numbers, weights and amounts from scanned invoices into Tally every day.", "extract"),
 ("Customers keep calling to ask where their shipment is.", "voice"),
 ("Branch staff ask head office the same questions about our rate card and claim rules.", "answer"),
 ("We want to know which customers are likely to stop shipping with us next quarter.", "forecast_ml"),
 ("Every complaint email has to go to the right team: damage, delay, billing or other.", "classify"),
 ("Managers want to ask how many shipments were delayed per route last month without waiting for IT.", "analyse_data"),
 ("When a shipment is delayed, someone should send the customer an apology with the new ETA.", "draft"),
 ("Drivers submit proof-of-delivery photos; we need the signature and date checked.", "extract"),
 ("Our two systems don't share customer IDs, so reports never match.", "not_ai"),
 ("We'd like the system to rebook a failed delivery slot automatically in the transport system.", "automate_action"),
 ("Sales wants a first draft of a quotation reply from the customer's enquiry email.", "draft"),
 ("Finance wants to flag invoices whose amounts look unusual compared with the route's history.", "forecast_ml"),
 ("New hires can't find the SOP for handling hazardous goods.", "answer"),
 ("Approvals for credit notes take a week because the form goes by email to three managers.", "not_ai"),
 ("WhatsApp messages from customers should be tagged by intent before an agent picks them up.", "classify"),
 ("Customers who call in Marathi or Hindi should be able to hear their shipment status.", "voice"),
 ("The CFO wants a monthly summary of the top reasons for delays, in plain English.", "draft"),
 ("Pull the GSTIN, invoice number and total from vendor bills arriving by email.", "extract"),
 ("The dispatch planner wants tomorrow's truck count estimated from bookings.", "forecast_ml"),
 ("Update the shipment status in our system when the driver's app marks delivery done.", "not_ai")]
llm = Llama(model_path=M, n_gpu_layers=-1, n_ctx=2048, verbose=False, seed=0)
SYS = "You map a client's business requirement to ONE AI task type. Types:\n" + "\n".join(f"- {k}: {v}" for k, v in TYPES.items()) + '\nReply JSON {"type": "<key>"}.'
ok = 0; wrong = []
for text, gold in R:
    o = llm.create_chat_completion(messages=[{"role": "system", "content": SYS}, {"role": "user", "content": text}], max_tokens=20, temperature=0, response_format={"type": "json_object"})["choices"][0]["message"]["content"]
    try: p = json.loads(o).get("type")
    except Exception: p = "?"
    ok += p == gold
    if p != gold: wrong.append((gold, p, text[:70]))
print(f"task-type mapping: {ok}/{len(R)} agree with the author's labels")
for w in wrong: print("  ", w)
