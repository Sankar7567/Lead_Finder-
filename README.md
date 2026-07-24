# LeadEnricher AI — MVP $5 Beta (V3)

This repository contains the complete zero-database MVP validation, local lead management, and cold outreach pipeline for LeadEnricher AI.

## Quickstart Guide

### 1. Install Requirements
Make sure you have Python 3.8+ installed, then run:
```bash
pip install -r requirements.txt
```

### 2. Configure Environment (`.env`)
The `.env` file has been generated with your live Groq and Web3Forms keys. 
If you want to send actual emails instead of printing drafts to the console, open `.env` and fill in your standard SMTP credentials (e.g., Gmail App Password):
- `SENDER_EMAIL="your_email@gmail.com"`
- `SENDER_PASSWORD="your_app_password_here"`

### 3. Test the Landing Page
The `index.html` landing page is pre-configured to use your Web3Forms key and features the $5 Beta design, video demo container, and Stripe data preview.
To view and test it locally:
```bash
python3 -m http.server 8000
```
Open `http://localhost:8000` in your browser. Submitting the form will show an in-page alert and dispatch the lead directly to the email associated with your Web3Forms account.

### 4. Manage Leads & Run Automated Outreach
Lead management is handled locally in `leads.csv`. The file comes with two pending examples: `stripe.com` and `vercel.com`.

- Add new leads by simply adding new rows to `leads.csv` in the format `domain,email,status`. Make sure `status` is set to `pending`.
- Alternatively, use the functions in `lead_manager.py` (like `add_leads_batch`) to pragmatically inject lists without duplicating existing targets.

To run the outreach campaign:
```bash
python email_outreach.py
```
**Execution Loop Behavior:**
1. Reads all leads from `leads.csv` where `status` is not `sent`.
2. Scrapes the domain using `BeautifulSoup`.
3. Calls Groq (`llama-3.3-70b-versatile`) to generate a highly personalized 3-sentence pitch.
4. Sends the email via standard SMTP (or prints to console if credentials are unset).
5. Updates the lead's status to `sent` in `leads.csv` so it isn't emailed twice.
6. Waits a random safe interval (5-10 seconds) before proceeding to the next prospect.
