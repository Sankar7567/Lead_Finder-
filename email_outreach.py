import os
import sys
import time
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
from bs4 import BeautifulSoup
from groq import Groq
from config import Config
import lead_manager

# Initialize Groq client
try:
    groq_client = Groq(api_key=Config.GROQ_API_KEY)
except Exception as e:
    print(f"[!] Error initializing Groq client: {e}")
    groq_client = None

def scrape_site(domain):
    """
    Fetches homepage text, stripping script and style tags.
    Handles timeouts gracefully.
    """
    url = f"https://{domain}" if not domain.startswith("http") else domain
        
    try:
        print(f"[*] Scraping {url}...")
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        # Catch connection timeouts
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        for script in soup(["script", "style", "nav", "footer"]):
            script.extract()
            
        text = soup.get_text(separator=' ')
        lines = (line.strip() for line in text.splitlines())
        clean_text = '\n'.join(phrase.strip() for line in lines for phrase in line.split("  ") if phrase)
        
        return clean_text[:3000]
    except requests.exceptions.Timeout:
        print(f"[!] Timeout error while scraping {domain}.")
        return None
    except Exception as e:
        print(f"[!] Failed to scrape {domain}: {e}")
        return None

def generate_pitch(domain_text):
    """
    Calls Groq API to write a highly deliverable, conversational cold email.
    """
    if not groq_client:
        return None
        
    print(f"[*] Generating personalized pitch...")
    
    prompt = f"""
    You are an expert founder writing a cold outreach email to another founder.
    I have scraped the website of a prospect.
    
    Website content:
    {domain_text}
    
    Write a conversational, plain-text email pitch. 
    
    STRICT RULES FOR DELIVERABILITY & ANTI-SPAM:
    1) Must be under 75 words. Short and punchy.
    2) DO NOT use spam trigger words (e.g., "100% FREE", "GUARANTEED", "BUY NOW", "Click here").
    3) DO NOT use excessive exclamation points or ALL CAPS.
    4) Include exactly 1 specific, non-generic detail scraped from their website in the first sentence to establish genuine relevance.
    5) Naturally mention my landing page URL: {Config.LANDING_PAGE_URL} in the context of an exclusive $5 early beta.
    
    Format: Start with "Hey," and end with "Best,". Do not include a Subject Line.
    """
    
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=200,
        )
        return chat_completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"[!] Groq API Error: {e}")
        return None

def send_email(to_email, subject, body):
    """
    Sends email using smtplib with proper MIME headers for deliverability.
    """
    if not Config.SENDER_EMAIL or not Config.SENDER_PASSWORD or "your_email" in Config.SENDER_EMAIL:
        print("\n" + "="*50)
        print(f"[DRAFT MODE - Credentials not set] TO: {to_email}")
        print(f"SUBJECT: {subject}")
        print("-" * 50)
        print(body)
        print("="*50 + "\n")
        return True 

    try:
        msg = MIMEMultipart()
        msg['From'] = Config.SENDER_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        # Set standard headers to improve deliverability
        msg['Reply-To'] = Config.SENDER_EMAIL
        
        # Anti-Spam Best Practice: Include List-Unsubscribe header
        msg['List-Unsubscribe'] = f"<mailto:{Config.SENDER_EMAIL}?subject=unsubscribe>"
        
        # Anti-Spam Best Practice: Provide clear opt-out instructions
        body_with_opt_out = body + "\n\n--\nTo opt out of future emails, please reply with 'unsubscribe'."
        
        # Plain text emails achieve significantly higher deliverability
        msg.attach(MIMEText(body_with_opt_out, 'plain'))
        
        server = smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT)
        server.starttls()
        server.login(Config.SENDER_EMAIL, Config.SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"[+] Successfully sent email to {to_email}")
        return True
    except smtplib.SMTPAuthenticationError:
        print("[!] SMTP Authentication Error: Check your App Password and email settings.")
        return False
    except Exception as e:
        print(f"[!] Failed to send email to {to_email}: {e}")
        return False

def execute_loop(max_leads=20):
    """
    Main batch processing execution loop with strict rate limiting.
    """
    print("[*] Starting LeadEnricher Deliverability Engine...")
    leads = lead_manager.load_leads()
    pending_leads = [lead for lead in leads if lead.get('status', '').lower() == 'pending']
    
    if not pending_leads:
        print("[*] No pending leads found in leads.csv.")
        return
        
    # Batch Processing Cap
    batch = pending_leads[:max_leads]
    print(f"[*] Found {len(pending_leads)} pending leads. Capping batch at {len(batch)} for safety.")
    
    for i, lead in enumerate(batch):
        domain = lead['domain']
        email = lead['email']
        
        print(f"\n--- Processing {i+1}/{len(batch)}: {domain} ---")
        
        # Consent Management: Check suppression list first
        if lead_manager.is_suppressed(email):
            print(f"[!] Skipping {email} (Found on suppression list). Marking as suppressed.")
            lead_manager.update_lead_status(email, status='suppressed')
            continue
            
        scraped_text = scrape_site(domain)
        if not scraped_text:
            print(f"[!] Skipping {domain} (Scraping failed). Marking as failed.")
            lead_manager.update_lead_status(email, status='failed')
            continue
            
        pitch = generate_pitch(scraped_text)
        if not pitch:
            print(f"[!] Skipping {domain} (Pitch generation failed).")
            continue
            
        subject = f"Quick question about {domain}"
        
        success = send_email(email, subject, pitch)
        
        if success:
            lead_manager.update_lead_status(email, status='sent')
        else:
            print(f"[!] Dispatch failed for {email}. Status remains pending.")
            # If SMTP auth fails, we should probably halt to avoid account lockouts
            if not Config.SENDER_PASSWORD or "your_email" in Config.SENDER_EMAIL:
                pass # Just draft mode
            else:
                print("[!] Halting execution due to potential SMTP failure to prevent account flags.")
                break
            
        if i < len(batch) - 1:
            # Human-Like Rate Limiting
            delay = random.uniform(25.0, 45.0)
            print(f"[*] Human-Like Rate Limiting: Waiting {delay:.2f} seconds before next send...")
            time.sleep(delay)
            
    print("\n[*] Batch Execution Finished.")

if __name__ == "__main__":
    Config.validate()
    
    if len(sys.argv) > 1 and sys.argv[1].lower() == 'demo':
        # Quick demo override without updating CSV status to test scraping/prompting
        domain = "stripe.com"
        email = "founder@stripe.com"
        print(f"[*] Running Quick Demo for {domain}")
        text = scrape_site(domain)
        if text:
            pitch = generate_pitch(text)
            if pitch:
                send_email(email, f"Quick question about {domain}", pitch)
    else:
        execute_loop(max_leads=20)
