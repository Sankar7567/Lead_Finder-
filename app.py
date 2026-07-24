import streamlit as st
import pandas as pd
import requests
from bs4 import BeautifulSoup
from groq import Groq
import os
from dotenv import load_dotenv
import json
import io

# Load environment variables
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# --- Page Configuration ---
st.set_page_config(
    page_title="LeadEnricher AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Utility Functions ---
def scrape_domain(domain):
    """Scrapes clean text from a domain."""
    if not domain.startswith("http://") and not domain.startswith("https://"):
        url = f"https://{domain}"
    else:
        url = domain
        domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
        
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        for script in soup(["script", "style", "nav", "footer"]):
            script.extract()
            
        text = soup.get_text(separator=' ')
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        clean_text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return clean_text[:3000], domain
    except Exception as e:
        return None, domain

def extract_intelligence(groq_client, model, domain, scraped_text):
    """Calls Groq to extract structured intelligence."""
    
    prompt = f"""
    You are an expert sales intelligence AI. Analyze the following scraped text from {domain}.
    
    Website content:
    {scraped_text}
    
    Extract the following details and return ONLY a valid JSON object. Do not include markdown code blocks, just the raw JSON.
    
    Format:
    {{
        "Company Name": "Name of the company",
        "Target Audience": "Who they sell to",
        "Pricing Model": "How they price (e.g., SaaS Tier, Usage-based, Freemium)",
        "Key Tech": "Any key technologies or features mentioned",
        "Personalized Icebreaker": "A 1-sentence hyper-personalized cold email hook complimenting what they do."
    }}
    """
    
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=model,
            temperature=0.1,
            max_tokens=500,
        )
        response_text = chat_completion.choices[0].message.content.strip()
        
        # Cleanup potential markdown wrap
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
            
        return json.loads(response_text)
    except Exception as e:
        st.error(f"Groq API Error for {domain}: {e}")
        return None

def generate_markdown_report(df):
    """Converts the DataFrame into a clean Markdown report."""
    report = "# ⚡ LeadEnricher AI - Batch Intelligence Report\n\n"
    for index, row in df.iterrows():
        report += f"## {row['Domain']} ({row['Company Name']})\n"
        report += f"- **Target Audience:** {row['Target Audience']}\n"
        report += f"- **Pricing Model:** {row['Pricing Model']}\n"
        report += f"- **Key Tech:** {row['Key Tech']}\n"
        report += f"> **Icebreaker:** *{row['Personalized Icebreaker']}*\n\n"
        report += "---\n\n"
    return report

# --- UI Components ---
st.title("⚡ LeadEnricher AI — Batch Intelligence Engine")
st.markdown("Automate prospect research, extract sales intelligence, and generate hyper-personalized icebreakers instantly.")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    if GROQ_API_KEY:
        st.success("✅ Groq API Key Found")
        groq_client = Groq(api_key=GROQ_API_KEY)
    else:
        st.error("❌ Groq API Key Missing from .env")
        groq_client = None
        
    st.markdown("---")
    model_choice = st.selectbox("AI Model", ["llama-3.3-70b-versatile", "mixtral-8x7b-32768"])
    
    st.markdown("---")
    st.markdown("### Export Formats Supported:")
    st.markdown("- CSV File\n- Markdown Report")

# Main Content
tab1, tab2 = st.tabs(["📝 Direct Input", "📁 File Upload"])

domains_to_process = []

with tab1:
    raw_domains = st.text_area("Enter target domains (one per line)", placeholder="stripe.com\nvercel.com", height=150)
    if raw_domains:
        domains_to_process = [d.strip() for d in raw_domains.split('\n') if d.strip()]

with tab2:
    uploaded_file = st.file_uploader("Upload CSV or TXT file (domains should be in the first column or separated by newlines)", type=["csv", "txt"])
    if uploaded_file is not None:
        if uploaded_file.name.endswith('.csv'):
            df_upload = pd.read_csv(uploaded_file)
            if not df_upload.empty:
                # Assume first column has domains
                domains_to_process = df_upload.iloc[:, 0].dropna().astype(str).tolist()
        else:
            content = uploaded_file.read().decode('utf-8')
            domains_to_process = [d.strip() for d in content.split('\n') if d.strip()]

# Processing Section
if domains_to_process:
    st.write(f"**Domains queued for enrichment:** {len(domains_to_process)}")
    
    if st.button("🚀 Start Batch Enrichment", type="primary"):
        if not groq_client:
            st.error("Please configure your Groq API Key to continue.")
        else:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            results = []
            
            for i, domain in enumerate(domains_to_process):
                status_text.text(f"Processing {i+1} of {len(domains_to_process)}... [Scraping DOM for {domain}]")
                
                scraped_text, clean_domain = scrape_domain(domain)
                
                if not scraped_text:
                    status_text.text(f"Processing {i+1} of {len(domains_to_process)}... [Failed to scrape {domain}]")
                    results.append({
                        "Domain": clean_domain,
                        "Company Name": "Error",
                        "Target Audience": "N/A",
                        "Pricing Model": "N/A",
                        "Key Tech": "N/A",
                        "Personalized Icebreaker": "Scraping Failed"
                    })
                else:
                    status_text.text(f"Processing {i+1} of {len(domains_to_process)}... [Querying Groq for {domain}]")
                    extracted_data = extract_intelligence(groq_client, model_choice, clean_domain, scraped_text)
                    
                    if extracted_data:
                        extracted_data["Domain"] = clean_domain
                        # Ensure standard ordering
                        ordered_data = {
                            "Domain": clean_domain,
                            "Company Name": extracted_data.get("Company Name", "Unknown"),
                            "Target Audience": extracted_data.get("Target Audience", "Unknown"),
                            "Pricing Model": extracted_data.get("Pricing Model", "Unknown"),
                            "Key Tech": extracted_data.get("Key Tech", "Unknown"),
                            "Personalized Icebreaker": extracted_data.get("Personalized Icebreaker", "Unknown")
                        }
                        results.append(ordered_data)
                    else:
                        results.append({
                            "Domain": clean_domain,
                            "Company Name": "Error",
                            "Target Audience": "N/A",
                            "Pricing Model": "N/A",
                            "Key Tech": "N/A",
                            "Personalized Icebreaker": "Extraction Failed"
                        })
                
                # Update progress
                progress = (i + 1) / len(domains_to_process)
                progress_bar.progress(progress)
                
            status_text.text("Done! Analysis Complete.")
            
            # Display Results
            if results:
                st.markdown("### 📊 Enrichment Results")
                df = pd.DataFrame(results)
                
                # Render sleek dataframe
                st.dataframe(df, use_container_width=True, hide_index=True)
                
                # Render interactive expanders
                st.markdown("### 🔍 Detailed Inspection")
                for res in results:
                    with st.expander(f"View Raw JSON: {res['Domain']}"):
                        st.json(res)
                
                # Export Section
                st.markdown("### 💾 Export")
                col1, col2, _ = st.columns([1, 1, 2])
                
                with col1:
                    csv = df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Download Results as CSV",
                        data=csv,
                        file_name='leadenricher_results.csv',
                        mime='text/csv',
                    )
                    
                with col2:
                    md_report = generate_markdown_report(df)
                    st.download_button(
                        label="📄 Download Report as Markdown",
                        data=md_report,
                        file_name='leadenricher_report.md',
                        mime='text/markdown',
                    )
