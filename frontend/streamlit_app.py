import streamlit as st
import requests
import os
import logging
import uuid  # Added to auto-generate enterprise compliance identifiers
from dotenv import load_dotenv

# Load environmental variables
load_dotenv()

# System logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Premium Enterprise UI Configuration
st.set_page_config(
    page_title="Apex Financial | Underwriting Portal", 
    page_icon="🏦", 
    layout="wide"
)

# FORCE CSS INJECTION: Overrides native Streamlit gray design with an institutional corporate theme
st.markdown("""
    <style>
        /* Base application theme override */
        .stApp {
            background-color: #F4F6F8 !important;
        }
        
        /* Form container elevation */
        [data-testid="stForm"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 12px !important;
            padding: 40px !important;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.05) !important;
        }
        
        /* Input field clean focus */
        input, select, .stSelectbox {
            border-radius: 6px !important;
        }
        
        /* Institutional Typography styling */
        h1 {
            color: #0F2942 !important;
            font-family: 'Inter', sans-serif !important;
            font-weight: 700 !important;
        }
        h3, h4 {
            color: #1A365D !important;
            font-family: 'Inter', sans-serif !important;
            font-weight: 600 !important;
            margin-top: 20px !important;
        }
        
        /* Custom institutional status cards */
        .corporate-card {
            background: #FFFFFF !important;
            padding: 24px !important;
            border-radius: 8px !important;
            border: 1px solid #E2E8F0 !important;
            border-top: 4px solid #0F2942 !important;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.02) !important;
            margin-bottom: 16px !important;
        }
        .corporate-card-accent {
            background: #FFFFFF !important;
            padding: 24px !important;
            border-radius: 8px !important;
            border: 1px solid #E2E8F0 !important;
            border-top: 4px solid #D4AF37 !important;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.02) !important;
            margin-bottom: 16px !important;
        }
    </style>
""", unsafe_allow_html=True)

# Top Brand Header & Operational Banner
st.title("🏦 APEX FINANCIAL CORP")
st.markdown("<p style='color: #4A5568; font-size: 1.2rem; margin-top: -15px;'>Automated Risk Architecture & Credit Underwriting Portal</p>", unsafe_allow_html=True)
st.markdown("---")

# Infrastructure Settings
api_url = os.getenv("API_URL", "http://localhost:8000")
REQUEST_TIMEOUT = 60

# Segmented Tabbed Interface to split data load cleanly
tab1, tab2 = st.tabs(["📝 New Credit Application", "📋 Active Underwriting Analytics"])

with tab1:
    with st.form("loan_application_form", clear_on_submit=False):
        
        # Section 1: Demographics
        st.markdown("### I. Core Demographics & Identity Verification")
        col1, col2, col3 = st.columns(3)
        with col1:
            applicant_name = st.text_input("Full Legal Name", placeholder="As shown on official ID")
        with col2:
            age = st.number_input("Applicant Age (Years)", min_value=18, max_value=100, step=1)
        with col3:
            location = st.text_input("Primary Residence (City, State)", placeholder="e.g. New York, NY")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Section 2: Employment & Income
        st.markdown("### II. Employment Structure & Verifiable Income")
        col4, col5, col6 = st.columns(3)
        with col4:
            employment_type = st.selectbox("Employment Classification", ["Employed", "Self-Employed", "Retired"])
        with col5:
            years_employed = st.number_input("Current Tenure (Years)", min_value=0.0, max_value=70.0, step=0.5)
        with col6:
            annual_income = st.number_input("Gross Annual Income ($)", min_value=0.0, step=5000.0, format="%.2f")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Section 3: Credit Risk Balance Sheet
        st.markdown("### III. Credit Bureau History & Liabilities")
        col7, col8, col9 = st.columns(3)
        with col7:
            credit_score = st.number_input("FICO Credit Score", min_value=300, max_value=850, value=700)
        with col8:
            existing_liabilities = st.number_input("Total Outstanding Liabilities ($)", min_value=0.0, step=1000.0, format="%.2f")
        with col9:
            payment_history = st.selectbox("Bureau Payment History Rating", ["Good", "Fair", "Poor"])
            
        st.markdown("<br>", unsafe_allow_html=True)
        col10, col11 = st.columns(2)
        with col10:
            previous_defaults = st.number_input("Derogatory Bureau Defaults Count", min_value=0, value=0, step=1)
        with col11:
            active_loans = st.number_input("Active Credit Facilities Count", min_value=0, value=0, step=1)

        st.markdown("<br>", unsafe_allow_html=True)
        
        # Section 4: Requested Capital Parameters
        st.markdown("### IV. Proposed Facility Terms")
        col12, col13, col14 = st.columns(3)
        with col12:
            loan_amount = st.number_input("Requested Principal Capital ($)", min_value=0.0, step=10000.0, format="%.2f")
        with col13:
            tenure_months = st.number_input("Amortization Schedule Term (Months)", min_value=1, max_value=360, value=180, step=12)
        with col14:
            loan_purpose = st.selectbox("Capital Deployment Purpose", ["Home", "Auto", "Education", "Business", "Personal"])

        st.markdown("<br><br>", unsafe_allow_html=True)
        
        # High-visibility action button
        submitted = st.form_submit_button("🚀 Execute Risk Evaluation Engine", use_container_width=True)

if submitted:
    validation_errors = []

    if not applicant_name or not applicant_name.strip():
        validation_errors.append("Compliance Exception: Full Legal Name is required for KYC lookup.")
    if annual_income <= 0:
        validation_errors.append("Underwriting Restriction: Gross Annual Income must be greater than 0.")
    if loan_amount <= 0:
        validation_errors.append("Underwriting Restriction: Requested Principal Capital cannot be zero.")

    if validation_errors:
        for error in validation_errors:
            st.error(error)
    else:
        # AUTOMATED ENTITY GENERATION: Keeps UI professional while perfectly fulfilling FastAPI Schema specs
        auto_application_id = f"APP-{uuid.uuid4().hex[:8].upper()}"
        auto_applicant_id = f"CUST-{uuid.uuid4().hex[:6].upper()}"

        payload = {
            "application_id": auto_application_id,  # RESTORED BACKEND VARIABLE
            "applicant_id": auto_applicant_id,      # RESTORED BACKEND VARIABLE
            "applicant_name": applicant_name,
            "age": int(age),
            "annual_income": float(annual_income),
            "employment_type": employment_type,
            "years_employed": float(years_employed),
            "location": location,
            "credit_score": int(credit_score),
            "existing_liabilities": float(existing_liabilities),
            "previous_defaults": int(previous_defaults),
            "active_loans": int(active_loans),
            "payment_history": payment_history,
            "loan_amount": float(loan_amount),
            "tenure_months": int(tenure_months),
            "loan_purpose": loan_purpose
        }

        try:
            with st.spinner("Processing structural credit matrices..."):
                response = requests.post(
                    f"{api_url}/loan/evaluate",
                    json=payload,
                    timeout=REQUEST_TIMEOUT
                )

            if response.status_code == 200:
                result = response.json()
                st.toast("Analysis Complete", icon="✅")
                
                st.markdown("## 📊 Automated Underwriting Evaluation Report")
                
                # Internal compliance tracking strip block
                st.markdown(
                    f"<p style='color:#718096; font-size:0.85rem; margin-top:-10px;'>"
                    f"Tracking Ref: <b>{auto_application_id}</b> &nbsp;|&nbsp; File Identity ID: <b>{auto_applicant_id}</b>"
                    f"</p>", 
                    unsafe_allow_html=True
                )
                
                decision = result.get("decision", "REVIEW").upper()
                
                if decision in ["APPROVE", "ACCEPTED"]:
                    st.success("### ✅ Application Recommended for Automated Approval")
                elif decision == "REVIEW":
                    st.warning("### ⚠️ Facility Flagged for Manual Credit Underwriter Review")
                else:
                    st.error("### 🛑 Application Fails Core Credit Risk Guidelines")

                # Metrics grid
                col_m1, col_m2, col_m3, col_m4 = st.columns(4)
                with col_m1:
                    st.metric(label="Decision Status", value=decision)
                with col_m2:
                    confidence_pct = result.get('confidence', 0) * 100
                    st.metric(label="Model Match Confidence", value=f"{confidence_pct:.1f}%")
                with col_m3:
                    st.metric(label="Composite Risk Score", value=f"{result.get('risk_score', 0):.2f}")
                with col_m4:
                    dti = result.get('dti_ratio', float('inf'))
                    dti_text = f"{dti:.2f}%" if dti != float('inf') else "Critical"
                    st.metric(label="Calculated DTI Ratio", value=dti_text)

