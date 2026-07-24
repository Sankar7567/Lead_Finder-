import os
import csv

def _ensure_file_exists(filepath):
    """Ensures the leads.csv file exists with the correct headers."""
    if not os.path.exists(filepath):
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['domain', 'email', 'status'])

def load_leads(filepath='leads.csv'):
    """Reads target leads from the CSV file."""
    _ensure_file_exists(filepath)
    leads = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            leads.append(row)
    return leads

def add_leads_batch(lead_list, filepath='leads.csv'):
    """
    Appends new target domains/emails to leads.csv without duplicating existing ones.
    lead_list is a list of dicts: [{'domain': '...', 'email': '...'}, ...]
    """
    _ensure_file_exists(filepath)
    existing_leads = load_leads(filepath)
    existing_domains = {lead['domain'].lower() for lead in existing_leads}
    
    added_count = 0
    with open(filepath, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        for lead in lead_list:
            domain = lead.get('domain', '').strip()
            email = lead.get('email', '').strip()
            if domain and domain.lower() not in existing_domains:
                writer.writerow([domain, email, 'pending'])
                existing_domains.add(domain.lower())
                added_count += 1
                
    print(f"[*] Added {added_count} new leads to {filepath}.")
    return added_count

def update_lead_status(email, status='sent', filepath='leads.csv'):
    """Updates a lead's status to prevent re-sending emails to the same prospect."""
    _ensure_file_exists(filepath)
    leads = load_leads(filepath)
    
    updated = False
    for lead in leads:
        if lead['email'].lower() == email.lower():
            lead['status'] = status
            updated = True
            
    if updated:
        # Rewrite the file with updated status
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['domain', 'email', 'status'])
            for lead in leads:
                writer.writerow([lead['domain'], lead['email'], lead['status']])
        print(f"[*] Updated status of {email} to '{status}'.")
    else:
        print(f"[!] Email {email} not found in {filepath}.")

def is_suppressed(email, filepath='unsubscribe.txt'):
    """Checks if an email is on the suppression (opt-out) list."""
    if not os.path.exists(filepath):
        return False
    with open(filepath, 'r', encoding='utf-8') as f:
        suppressed = {line.strip().lower() for line in f if line.strip()}
    return email.lower() in suppressed

if __name__ == "__main__":
    # Quick test
    _ensure_file_exists('leads.csv')
    add_leads_batch([
        {'domain': 'example.com', 'email': 'founder@example.com'},
        {'domain': 'test.com', 'email': 'ceo@test.com'}
    ])
    print("Current Leads:")
    for l in load_leads():
        print(l)
