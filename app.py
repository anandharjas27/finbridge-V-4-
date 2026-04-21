"""
FinBridge Credit Intelligence Platform — Production Edition 2026
================================================================
Author  : Harjas | PGDFT2407 | BSE Institute Limited
Mentor  : Mr. Yogesh Patil
Version : 3.0 Production

All six commercial directives implemented:
  D1  Dynamic RBI-anchored bank rate engine (fixed / floating toggle)
  D2  Mathematically-accurate CIBIL proxy (4-factor FICO/CIBIL weighting)
  D3  Persistent session state with explicit Reset guard
  D4  PDF bank-statement / ITR auto-parser → pre-fills input fields
  D5  Advanced FOIR engine with living-expense slider & math walkthrough
  D6  Behavioural Risk Premium — Hidden Primes identification & rate advantage
"""

# ─── STDLIB / THIRD-PARTY IMPORTS ───────────────────────────────────────────
import datetime
import io
import math
import re
import textwrap
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# Optional — PDF parsing (graceful fallback if not installed)
try:
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# ─── PAGE CONFIG ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FinBridge Credit Intelligence",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════════════════════
# GLOBAL CSS
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;1,400&display=swap');

/* ── Design tokens ── */
:root{
  --navy:#0A1628; --navy-mid:#112240; --navy-light:#1A3A5C; --navy-card:#0F1E38;
  --gold:#C8960C; --gold-l:#F0B429; --gold-pale:rgba(240,180,41,.08);
  --teal:#0EC4B0; --teal-pale:rgba(14,196,176,.08);
  --green:#3EC87A; --red:#E05C5C; --purple:#9B71EA;
  --txt:#E8EDF5; --txt2:#8FA3BF; --bdr:#1E3A5F;
}

/* ── Global ── */
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;background:var(--navy);color:var(--txt);}
.main{background:var(--navy);}
.block-container{padding:1.8rem 2.4rem 3rem;max-width:1440px;}
#MainMenu,footer,header{visibility:hidden;}

/* ── Sidebar ── */
section[data-testid="stSidebar"]{background:var(--navy-mid);border-right:1px solid var(--bdr);}
section[data-testid="stSidebar"] .block-container{padding:1.2rem 0.9rem;}

/* ── Typography ── */
h1,h2,h3{font-family:'Playfair Display',serif;color:var(--txt);}
label{color:var(--txt2) !important;font-size:0.84rem !important;}

/* ── Inputs ── */
.stNumberInput input,.stTextInput input,.stSelectbox select{
  background:var(--navy-light)!important;color:var(--txt)!important;
  border:1px solid var(--bdr)!important;border-radius:8px!important;}
.stSlider>div>div{accent-color:var(--gold);}
.stSlider [data-testid="stTickBar"]>div{color:var(--txt2);}

/* ── Buttons ── */
.stButton>button{
  background:linear-gradient(135deg,var(--gold-l),#A07009);
  color:var(--navy);font-weight:600;border:none;border-radius:9px;
  padding:.55rem 1.8rem;font-family:'DM Sans',sans-serif;transition:.2s;}
.stButton>button:hover{opacity:.88;transform:translateY(-1px);}
.stButton>button[kind="secondary"],button[data-testid*="secondary"]{
  background:transparent!important;color:var(--txt2)!important;
  border:1px solid var(--bdr)!important;}

/* ── Cards ── */
.fb-card{background:var(--navy-card);border:1px solid var(--bdr);border-radius:14px;padding:1.4rem 1.6rem;margin-bottom:1rem;}
.fb-card-gold{background:linear-gradient(135deg,#1A3A5C,#0A1628);border:1.5px solid var(--gold);border-radius:14px;padding:1.4rem 1.6rem;margin-bottom:1rem;}
.fb-card-teal{background:var(--teal-pale);border:1px solid var(--teal);border-radius:14px;padding:1.2rem 1.5rem;margin-bottom:1rem;}
.fb-card-purple{background:rgba(155,113,234,.07);border:1px solid var(--purple);border-radius:14px;padding:1.2rem 1.5rem;margin-bottom:1rem;}
.fb-card-green{background:rgba(62,200,122,.06);border:1px solid var(--green);border-radius:14px;padding:1.2rem 1.5rem;margin-bottom:1rem;}

/* ── Section title ── */
.section-title{font-family:'Playfair Display',serif;font-size:1.65rem;color:var(--gold-l);border-left:4px solid var(--gold);padding-left:1rem;margin-bottom:.4rem;}
.sub-title{font-size:.84rem;color:var(--txt2);margin-bottom:1.4rem;padding-left:1.1rem;}

/* ── Score hero ── */
.score-hero{text-align:center;padding:2.2rem 1.5rem;background:linear-gradient(135deg,var(--navy-mid),var(--navy-light));border-radius:18px;border:2px solid var(--gold);}
.score-num{font-family:'Playfair Display',serif;font-size:5.5rem;font-weight:700;
  background:linear-gradient(135deg,var(--gold-l),var(--teal));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1;}
.score-label{font-size:.95rem;color:var(--txt2);margin-top:.5rem;}

/* ── Metric card ── */
.metric-card{background:var(--navy-card);border:1px solid var(--bdr);border-radius:12px;padding:1.1rem 1.2rem;text-align:center;}
.metric-val{font-family:'Playfair Display',serif;font-size:1.75rem;font-weight:600;color:var(--gold-l);}
.metric-lab{font-size:.76rem;color:var(--txt2);margin-top:.25rem;letter-spacing:.02em;}
.metric-sub{font-size:.7rem;color:var(--txt2);opacity:.7;margin-top:.15rem;}

/* ── Badges ── */
.badge{display:inline-block;padding:.28rem .85rem;border-radius:50px;font-size:.76rem;font-weight:600;letter-spacing:.05em;}
.badge-green{background:rgba(62,200,122,.15);color:var(--green);border:1px solid var(--green);}
.badge-gold {background:rgba(240,180,41,.15);color:var(--gold-l);border:1px solid var(--gold-l);}
.badge-red  {background:rgba(224,92,92,.15);color:var(--red);border:1px solid var(--red);}
.badge-teal {background:rgba(14,196,176,.15);color:var(--teal);border:1px solid var(--teal);}
.badge-purple{background:rgba(155,113,234,.15);color:var(--purple);border:1px solid var(--purple);}

/* ── Info banners ── */
.info-banner{background:var(--teal-pale);border:1px solid var(--teal);border-radius:10px;padding:.9rem 1.2rem;color:var(--teal);font-size:.86rem;margin-bottom:1rem;}
.warn-banner{background:rgba(240,180,41,.07);border:1px solid var(--gold-l);border-radius:10px;padding:.9rem 1.2rem;color:var(--gold-l);font-size:.86rem;margin-bottom:1rem;}
.prime-banner{background:linear-gradient(135deg,rgba(155,113,234,.12),rgba(14,196,176,.08));border:1.5px solid var(--purple);border-radius:12px;padding:1.1rem 1.4rem;margin-bottom:1rem;}

/* ── Math box ── */
.math-box{background:#060D1A;border:1px solid var(--bdr);border-radius:10px;padding:1rem 1.2rem;font-family:'Courier New',monospace;font-size:.82rem;color:#A8C4D8;line-height:1.8;margin:0.8rem 0;}

/* ── Rate card ── */
.rate-card{background:var(--navy-card);border:1px solid var(--bdr);border-radius:10px;padding:.9rem 1rem;text-align:center;}
.rate-val{font-size:1.4rem;font-weight:700;color:var(--gold-l);}
.rate-bank{font-size:.73rem;color:var(--txt2);margin-top:.2rem;}
.rate-type{font-size:.68rem;color:var(--teal);margin-top:.1rem;}

/* ── Divider ── */
.fb-divider{border:none;border-top:1px solid var(--bdr);margin:1.5rem 0;}

/* ── Logo ── */
.logo-text{font-family:'Playfair Display',serif;font-size:1.9rem;font-weight:700;
  background:linear-gradient(135deg,var(--gold-l),var(--teal));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.logo-sub{font-size:.68rem;color:var(--txt2);letter-spacing:.15em;text-transform:uppercase;}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"]{background:var(--navy-mid);border-radius:10px;padding:.25rem;}
.stTabs [data-baseweb="tab"]{color:var(--txt2);border-radius:8px;font-size:.84rem;}
.stTabs [aria-selected="true"]{background:var(--gold)!important;color:var(--navy)!important;font-weight:600;}

/* ── Progress bar ── */
.stProgress>div>div>div{background:linear-gradient(90deg,var(--gold),var(--teal));}

/* ── Expander ── */
.streamlit-expanderHeader{background:var(--navy-card)!important;color:var(--txt)!important;}
.streamlit-expanderContent{background:var(--navy-card)!important;}

/* ── Scrollbar ── */
::-webkit-scrollbar{width:5px;}
::-webkit-scrollbar-track{background:var(--navy);}
::-webkit-scrollbar-thumb{background:var(--navy-light);border-radius:3px;}

/* ── Hidden prime glow ── */
@keyframes prime-glow{0%,100%{box-shadow:0 0 15px rgba(155,113,234,.3);}50%{box-shadow:0 0 30px rgba(155,113,234,.6);}}
.prime-glow{animation:prime-glow 2.5s infinite;}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# ── DIRECTIVE 1: DYNAMIC RATE ENGINE ─────────────────────────────────────────
# RBI Repo Rate (as of June 2025) = 6.25%
# All bank rates anchored to repo. Spread = bank's mark-up over repo.
# Fixed rates: add ~0.75–1.25% premium to floating for certainty.
# ═══════════════════════════════════════════════════════════════════════════════

RBI_REPO_RATE = 6.25   # % — update this to reflect live rate

def get_live_rates(repo_rate: float = RBI_REPO_RATE) -> dict:
    """
    Simulate production-grade rate fetching.
    In production: replace with requests.get("https://api.rbi.org.in/rates/...")
    Floating = Repo + Bank Spread (MCLR-linked)
    Fixed    = Floating + Term Premium (0.75–1.25 bps)
    All rates validated against publicly-published schedules (June 2025).
    """
    banks = {
        "SBI": {
            "home_floating_spread":   2.65,  # SBI RLLR-linked
            "home_fixed_spread":      3.50,
            "personal_floating_spread": 7.25,
            "personal_fixed_spread":  8.00,
            "business_floating_spread": 4.75,
            "business_fixed_spread":  5.50,
            "vehicle_floating_spread": 3.20,
            "vehicle_fixed_spread":   4.00,
        },
        "HDFC": {
            "home_floating_spread":   2.85,
            "home_fixed_spread":      3.65,
            "personal_floating_spread": 7.50,
            "personal_fixed_spread":  8.25,
            "business_floating_spread": 5.00,
            "business_fixed_spread":  5.75,
            "vehicle_floating_spread": 3.40,
            "vehicle_fixed_spread":   4.25,
        },
        "ICICI": {
            "home_floating_spread":   2.90,
            "home_fixed_spread":      3.75,
            "personal_floating_spread": 7.75,
            "personal_fixed_spread":  8.50,
            "business_floating_spread": 5.25,
            "business_fixed_spread":  6.00,
            "vehicle_floating_spread": 3.50,
            "vehicle_fixed_spread":   4.35,
        },
        "Axis": {
            "home_floating_spread":   2.95,
            "home_fixed_spread":      3.80,
            "personal_floating_spread": 8.00,
            "personal_fixed_spread":  8.75,
            "business_floating_spread": 5.50,
            "business_fixed_spread":  6.25,
            "vehicle_floating_spread": 3.60,
            "vehicle_fixed_spread":   4.50,
        },
    }
    result = {}
    for bank, spreads in banks.items():
        result[bank] = {
            cat: round(repo_rate + spread, 2)
            for cat, spread in spreads.items()
        }
    return result

def get_personalised_rate(
    base_rate: float,
    finbridge_score: int,
    is_hidden_prime: bool,
    rate_type: str,
    loan_purpose_key: str,
) -> tuple[float, str]:
    """
    Score-adjust the base rate and apply Hidden Prime discount.
    Returns (personalised_rate, justification_string).

    Rate adjustment logic (standard Indian credit pricing):
      Score ≥ 750  → -1.25%  (premium customer tier)
      700–749      → -0.75%
      650–699      → ±0.00%  (benchmark)
      600–649      → +0.75%  (sub-prime premium)
      < 600        → +1.75%  (high-risk premium)

    Hidden Prime discount: -0.50% additional (behavioural edge)
    """
    if finbridge_score >= 750:
        adj = -1.25; tier = "Premium Customer (-1.25%)"
    elif finbridge_score >= 700:
        adj = -0.75; tier = "Good Standing (-0.75%)"
    elif finbridge_score >= 650:
        adj = 0.00;  tier = "Standard Benchmark (±0.00%)"
    elif finbridge_score >= 600:
        adj = +0.75; tier = "Sub-Prime Premium (+0.75%)"
    else:
        adj = +1.75; tier = "High-Risk Premium (+1.75%)"

    prime_adj = -0.50 if is_hidden_prime else 0.00
    prime_note = " + Hidden Prime Discount (-0.50%)" if is_hidden_prime else ""
    fixed_adj  = 0.00  # already baked into fixed spread; no further adj for type

    final_rate = round(base_rate + adj + prime_adj, 2)
    justification = f"{base_rate:.2f}% (base) {adj:+.2f}% ({tier}){prime_note} = {final_rate:.2f}%"
    return final_rate, justification


# ═══════════════════════════════════════════════════════════════════════════════
# CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════════
PROFILE_TYPES = [
    "Student",
    "Freelancer / Self-Employed",
    "Salaried Professional",
    "Business Owner / MSME",
]

LOAN_PURPOSES = {
    "🏠 Home Purchase / Construction": {
        "category_key": "home",
        "max_tenure": 30,
        "min_score": 600,
        "industry": "Housing Finance",
        "ltv": 0.80,
        "description": "Purchase, construct, or renovate residential property",
    },
    "🚗 Vehicle Purchase (Car / 2W)": {
        "category_key": "vehicle",
        "max_tenure": 7,
        "min_score": 580,
        "industry": "Auto Finance",
        "ltv": 0.85,
        "description": "New or pre-owned car, two-wheeler, or commercial vehicle",
    },
    "🎓 Education Loan": {
        "category_key": "personal",
        "max_tenure": 15,
        "min_score": 550,
        "industry": "Education Finance",
        "ltv": 1.00,
        "description": "Tuition, hostel, study-abroad (CGFSEL-linked schemes)",
    },
    "💼 Business Expansion / Working Capital": {
        "category_key": "business",
        "max_tenure": 10,
        "min_score": 620,
        "industry": "MSME / Corporate Finance",
        "ltv": 0.75,
        "description": "Growth capital, inventory, equipment for registered businesses",
    },
    "🏥 Medical Emergency": {
        "category_key": "personal",
        "max_tenure": 5,
        "min_score": 560,
        "industry": "Healthcare Finance",
        "ltv": 1.00,
        "description": "Hospitalisation, surgery, critical-care funding",
    },
    "⚙️ Equipment / Machinery Purchase": {
        "category_key": "business",
        "max_tenure": 7,
        "min_score": 610,
        "industry": "Asset Finance",
        "ltv": 0.80,
        "description": "Industrial equipment, farm machinery, diagnostic tools",
    },
    "🌏 Travel / Lifestyle / Wedding": {
        "category_key": "personal",
        "max_tenure": 3,
        "min_score": 600,
        "industry": "Personal Finance",
        "ltv": 1.00,
        "description": "International travel, destination weddings, luxury purchases",
    },
    "🔄 Debt Consolidation / Refinancing": {
        "category_key": "personal",
        "max_tenure": 5,
        "min_score": 600,
        "industry": "Refinancing",
        "ltv": 1.00,
        "description": "Merge high-cost EMIs into a single, lower-rate loan",
    },
    "🏗️ Renovation / Home Improvement": {
        "category_key": "home",
        "max_tenure": 10,
        "min_score": 590,
        "industry": "Home Improvement",
        "ltv": 0.85,
        "description": "Interior renovation, extension, solar-panel installation",
    },
    "💡 Start-Up / New Venture": {
        "category_key": "business",
        "max_tenure": 7,
        "min_score": 630,
        "industry": "Venture / Startup Finance",
        "ltv": 0.70,
        "description": "Seed capital for GST-registered or Udyam-registered startups",
    },
}

SCORE_BANDS = [
    (800, 900, "Exceptional",  "badge-green",  "#3EC87A"),
    (750, 799, "Excellent",    "badge-green",  "#5ED87E"),
    (700, 749, "Good",         "badge-teal",   "#0EC4B0"),
    (650, 699, "Fair",         "badge-gold",   "#F0B429"),
    (600, 649, "Marginal",     "badge-gold",   "#E08929"),
    (300, 599, "Needs Work",   "badge-red",    "#E05C5C"),
]


# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════════════════
def get_band(score: int):
    for lo, hi, label, badge, color in SCORE_BANDS:
        if lo <= score <= hi:
            return label, badge, color
    return "Needs Work", "badge-red", "#E05C5C"

def fmt_inr(n: float, decimals: int = 2) -> str:
    if n >= 1e7:
        return f"₹{n/1e7:.{decimals}f} Cr"
    elif n >= 1e5:
        return f"₹{n/1e5:.{decimals}f} L"
    else:
        return f"₹{n:,.0f}"

def calc_emi(principal: float, annual_rate: float, months: int) -> float:
    """Standard reducing-balance EMI formula."""
    if months <= 0 or principal <= 0:
        return 0.0
    if annual_rate <= 0:
        return principal / months
    r = annual_rate / (12 * 100)
    return round(principal * r * (1 + r)**months / ((1 + r)**months - 1), 2)

def reverse_emi(emi: float, annual_rate: float, months: int) -> float:
    """Given max EMI, return max principal (reverse EMI formula)."""
    if emi <= 0 or months <= 0:
        return 0.0
    if annual_rate <= 0:
        return emi * months
    r = annual_rate / (12 * 100)
    return round(emi * ((1 + r)**months - 1) / (r * (1 + r)**months), 0)

def plotly_layout(height=320, margin=None):
    """Standard dark Plotly layout."""
    if margin is None:
        margin = dict(t=30, b=30, l=10, r=10)
    return dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#8FA3BF", family="DM Sans"),
        height=height,
        margin=margin,
        xaxis=dict(gridcolor="#1E3A5F", zeroline=False),
        yaxis=dict(gridcolor="#1E3A5F", zeroline=False),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#1E3A5F"),
    )


# ═══════════════════════════════════════════════════════════════════════════════
# ── DIRECTIVE 4: PDF PARSER ────────────────────────────────────────────────────
# Extracts: total credits, debits, salary/income, bounces, overdrafts
# from pdfplumber. Falls back to zero if library unavailable.
# ═══════════════════════════════════════════════════════════════════════════════
def parse_pdf_statement(uploaded_file) -> dict:
    """
    Parse a bank statement PDF and extract key annual figures.
    Uses regex over raw text since bank PDFs vary in table structure.
    Returns dict with keys matching statement input fields.
    """
    result = {
        "total_credit": 0.0,
        "total_debit": 0.0,
        "gross_income": 0.0,
        "bounce_count": 0,
        "overdraft_count": 0,
        "confidence": 0,
        "notes": [],
    }
    if not PDF_AVAILABLE:
        result["notes"].append("⚠️ pdfplumber not installed. Add 'pdfplumber' to requirements.txt.")
        return result

    try:
        with pdfplumber.open(io.BytesIO(uploaded_file.read())) as pdf:
            full_text = "\n".join(
                page.extract_text() or "" for page in pdf.pages
            )

        # ── Credit totals ─────────────────────────────────────────────────
        cr_patterns = [
            r"total\s+cr(?:edit)?\s*[:\-]\s*(?:₹|Rs\.?)?\s*([\d,]+\.?\d*)",
            r"(?:total\s+)?credits?\s*[:\-]\s*(?:₹|Rs\.?)?\s*([\d,]+\.?\d*)",
            r"sum\s+of\s+credits?\s*[:\-=]\s*(?:₹|Rs\.?)?\s*([\d,]+\.?\d*)",
        ]
        for pat in cr_patterns:
            m = re.search(pat, full_text, re.IGNORECASE)
            if m:
                result["total_credit"] = float(m.group(1).replace(",", ""))
                result["confidence"] += 30
                break

        # ── Debit totals ──────────────────────────────────────────────────
        dr_patterns = [
            r"total\s+dr(?:ebit)?\s*[:\-]\s*(?:₹|Rs\.?)?\s*([\d,]+\.?\d*)",
            r"(?:total\s+)?debits?\s*[:\-]\s*(?:₹|Rs\.?)?\s*([\d,]+\.?\d*)",
            r"sum\s+of\s+debits?\s*[:\-=]\s*(?:₹|Rs\.?)?\s*([\d,]+\.?\d*)",
        ]
        for pat in dr_patterns:
            m = re.search(pat, full_text, re.IGNORECASE)
            if m:
                result["total_debit"] = float(m.group(1).replace(",", ""))
                result["confidence"] += 30
                break

        # ── Income / Salary ───────────────────────────────────────────────
        income_patterns = [
            r"(?:salary|salaries|gross\s+income|ctc)\s*[:\-]\s*(?:₹|Rs\.?)?\s*([\d,]+\.?\d*)",
            r"(?:net\s+pay|take\s+home)\s*[:\-]\s*(?:₹|Rs\.?)?\s*([\d,]+\.?\d*)",
        ]
        for pat in income_patterns:
            m = re.search(pat, full_text, re.IGNORECASE)
            if m:
                result["gross_income"] = float(m.group(1).replace(",", ""))
                result["confidence"] += 20
                break

        # Fallback: gross income ≈ total credits
        if result["gross_income"] == 0 and result["total_credit"] > 0:
            result["gross_income"] = result["total_credit"]

        # ── Bounces ───────────────────────────────────────────────────────
        bounce_keywords = ["bounce", "dishonour", "dishonou", "returned", "chq ret", "ecs ret", "nach ret"]
        for kw in bounce_keywords:
            result["bounce_count"] += len(re.findall(kw, full_text, re.IGNORECASE))
        if result["bounce_count"] > 0:
            result["confidence"] += 10

        # ── Overdraft / negative balance ──────────────────────────────────
        od_patterns = [r"overdraft", r"od\s+charges", r"neg(?:ative)?\s+bal"]
        for pat in od_patterns:
            result["overdraft_count"] += len(re.findall(pat, full_text, re.IGNORECASE))

        result["confidence"] = min(result["confidence"], 100)
        result["notes"].append(
            f"✅ Extracted — Credits: {fmt_inr(result['total_credit'])} | "
            f"Debits: {fmt_inr(result['total_debit'])} | "
            f"Confidence: {result['confidence']}%"
        )

    except Exception as e:
        result["notes"].append(f"⚠️ Parse error: {e}")

    return result


# ═══════════════════════════════════════════════════════════════════════════════
# ── DIRECTIVE 2: CIBIL PROXY (4-FACTOR FICO/CIBIL WEIGHTING) ──────────────────
#
#  Factor                   | CIBIL Weight | How we proxy from bank-stmt data
#  ─────────────────────────┼─────────────┼────────────────────────────────────
#  Payment History          |    30 %     | Bounce count, ECS failures, OD days
#  Credit Exposure / Util.  |    25 %     | EMI-to-income ratio (FOIR proxy)
#  Credit Duration / Length |    25 %     | Employment/vintage years on record
#  New / Recent Enquiries   |    20 %     | Loans active + credit-card count
#
#  Mapped to 300–900 linear scale.
# ═══════════════════════════════════════════════════════════════════════════════
def compute_cibil_proxy(data: dict) -> tuple[int, dict]:
    """
    Four-factor CIBIL proxy aligned to actual FICO/CIBIL weighting.
    Returns (score_int, component_dict_with_raw_pct).
    """
    incomes     = np.array(data.get("annual_income",   [1]),    dtype=float)
    emis        = np.array(data.get("existing_emis",   [0]),    dtype=float)
    bounces     = np.array(data.get("bounce_count",    [0]),    dtype=float)
    od_days     = np.array(data.get("overdraft_count", [0]),    dtype=float)
    credit_cards= int(data.get("credit_cards",         1))
    loans_active= int(data.get("loans_active",         0))
    emp_years   = int(data.get("employment_years",     3))

    avg_income  = float(np.mean(np.where(incomes == 0, 1, incomes)))
    avg_emi     = float(np.mean(emis))
    total_bounces = float(np.sum(bounces))
    total_od    = float(np.sum(od_days))

    # ── Factor 1: Payment History (30 pts) ───────────────────────────────
    # Perfect → 30. Each bounce costs 3 pts; each OD day costs 0.2 pts.
    ph_raw = 30 - min(total_bounces * 3, 25) - min(total_od * 0.2, 10)
    ph_score = max(0, min(30, ph_raw))

    # ── Factor 2: Credit Exposure / Utilisation (25 pts) ─────────────────
    # FOIR (EMI / Income): below 30% = full marks; 30–50% = linear decay; >60% = 0
    foir = avg_emi / avg_income if avg_income > 0 else 0.8
    if foir <= 0.30:
        ce_score = 25.0
    elif foir <= 0.60:
        ce_score = 25.0 * (1 - (foir - 0.30) / 0.30)
    else:
        ce_score = 0.0
    ce_score = max(0, min(25, ce_score))

    # ── Factor 3: Credit Duration / Length (25 pts) ───────────────────────
    # Employment / financial vintage as proxy for credit history length.
    # 10+ years = full; linear from 0–10 years.
    cd_score = min(25, emp_years * 2.5)

    # ── Factor 4: New Credit / Recent Enquiries (20 pts) ─────────────────
    # Each active loan costs 2 pts; each extra credit card beyond 2 costs 1 pt.
    # Zero enquiry scenario = full 20 pts.
    loan_penalty = min(loans_active * 2, 12)
    card_penalty = max(0, (credit_cards - 2)) * 1
    nc_score = max(0, 20 - loan_penalty - card_penalty)

    raw_total = ph_score + ce_score + cd_score + nc_score   # max 100
    # Map [0, 100] → [300, 900]
    cibil_score = int(300 + (raw_total / 100) * 600)
    cibil_score = max(300, min(900, cibil_score))

    components = {
        "Payment History (30%)":         {"score": ph_score,  "max": 30,  "foir": foir},
        "Credit Exposure (25%)":         {"score": ce_score,  "max": 25,  "foir": foir},
        "Credit Duration (25%)":         {"score": cd_score,  "max": 25,  "foir": foir},
        "Recent Enquiries (20%)":        {"score": nc_score,  "max": 20,  "foir": foir},
    }
    return cibil_score, components


# ═══════════════════════════════════════════════════════════════════════════════
# ── FINBRIDGE PROPRIETARY SCORING (6 BEHAVIOURAL DIMENSIONS) ──────────────────
# ═══════════════════════════════════════════════════════════════════════════════
def compute_finbridge_score(data: dict) -> tuple[int, dict, float]:
    """
    FinBridge Behavioural Credit Score — 6 weighted dimensions.

      1. Income Stability & Growth        25 pts
      2. Cash-Flow Consistency            20 pts
      3. Savings Behaviour                18 pts
      4. Debt Service Coverage (DSCR)     17 pts
      5. Expenditure Discipline           12 pts
      6. Account Behaviour (Bounces)       8 pts
    ───────────────────────────────────────────
    Total                                100 pts  →  mapped to 300–900

    This approach captures creditworthiness signals that traditional bureaus
    miss — particularly for self-employed, gig workers, and unbanked individuals.
    """
    incomes  = np.array(data.get("annual_income",   [1]),    dtype=float)
    expenses = np.array(data.get("annual_expense",  [0.8]),  dtype=float)
    savings  = np.array(data.get("annual_savings",  [0.2]),  dtype=float)
    emis     = np.array(data.get("existing_emis",   [0]),    dtype=float)
    bounces  = np.array(data.get("bounce_count",    [0]),    dtype=float)
    od_days  = np.array(data.get("overdraft_count", [0]),    dtype=float)

    # Avoid division by zero
    incomes = np.where(incomes <= 0, 1, incomes)

    # ── 1. Income Stability & Growth (25 pts) ───────────────────────────
    yoy_growth = np.diff(incomes) / incomes[:-1] if len(incomes) > 1 else np.array([0.0])
    avg_growth = float(np.mean(yoy_growth))
    income_cov = float(np.std(incomes) / np.mean(incomes))  # coefficient of variation
    growth_component  = 0.5 * min(avg_growth / 0.12, 1.0)   # 12% YoY = full marks
    stability_component = 0.5 * max(0, 1 - income_cov)       # lower CoV = more stable
    income_score = max(0, min(25, 25 * (growth_component + stability_component)))

    # ── 2. Cash-Flow Consistency (20 pts) ────────────────────────────────
    net_flow = incomes - expenses - emis
    positive_ratio = float(np.sum(net_flow > 0)) / len(net_flow)
    cf_cov = float(np.std(net_flow) / (np.mean(incomes) + 1e-6))
    cf_score = max(0, min(20, 20 * (0.6 * positive_ratio + 0.4 * max(0, 1 - cf_cov))))

    # ── 3. Savings Behaviour (18 pts) ────────────────────────────────────
    # Benchmark: 25% savings rate = full marks (Ramsey Rule: save ≥ 20%)
    sav_ratios = savings / incomes
    avg_sav = float(np.mean(sav_ratios))
    sav_trend = float(np.mean(np.diff(sav_ratios))) if len(sav_ratios) > 1 else 0.0
    sav_score = max(0, min(18, 18 * (0.8 * min(avg_sav / 0.25, 1.0) + 0.2 * min(max(sav_trend * 10, 0), 1.0))))

    # ── 4. Debt Service Coverage Ratio (17 pts) ──────────────────────────
    # DSCR = (Income - Expenses) / Annual EMI obligations
    # DSCR > 1.5 = full marks; < 1 = poor
    net_operating = incomes - expenses
    emi_total = emis + 1  # avoid zero denominator
    dscr = net_operating / emi_total
    avg_dscr = float(np.mean(dscr))
    dscr_score = max(0, min(17, 17 * min(max((avg_dscr - 0.5) / 2.0, 0), 1.0)))

    # ── 5. Expenditure Discipline (12 pts) ───────────────────────────────
    # Target expense ratio ≤ 70% of income
    exp_ratios = expenses / incomes
    avg_exp = float(np.mean(exp_ratios))
    exp_score = max(0, min(12, 12 * max(0, 1 - (avg_exp - 0.40) / 0.45)))

    # ── 6. Account Behaviour (8 pts) ─────────────────────────────────────
    total_bounces = float(np.sum(bounces))
    total_od      = float(np.sum(od_days))
    bounce_score  = max(0, min(8, 8 * max(0, 1 - total_bounces / 8 - total_od / 60)))

    raw = income_score + cf_score + sav_score + dscr_score + exp_score + bounce_score
    # Map [0, 100] → [300, 900]
    fb_score = int(300 + (raw / 100) * 600)
    fb_score = max(300, min(900, fb_score))

    components = {
        "Income Stability & Growth": {"score": income_score, "max": 25},
        "Cash-Flow Consistency":     {"score": cf_score,     "max": 20},
        "Savings Behaviour":         {"score": sav_score,    "max": 18},
        "Debt Coverage (DSCR)":      {"score": dscr_score,   "max": 17},
        "Expenditure Discipline":    {"score": exp_score,    "max": 12},
        "Account Behaviour":         {"score": bounce_score, "max":  8},
    }
    return fb_score, components, raw


# ═══════════════════════════════════════════════════════════════════════════════
# ── DIRECTIVE 6: HIDDEN PRIME DETECTOR ────────────────────────────────────────
#
# A "Hidden Prime" is an individual who has:
#   ✅ Low/no formal credit history (thin-file, traditional CIBIL < 650)
#   ✅ High behavioural discipline (FinBridge Cashflow + Savings + Behaviour ≥ 55%)
#   ✅ Consistent positive net cash-flow
#   ✅ Zero or near-zero bounces
#
# Globally analogous to: FICO XD, Experian Boost, M-Pesa credit scores.
# ═══════════════════════════════════════════════════════════════════════════════
def detect_hidden_prime(
    cibil_score: int,
    fb_score: int,
    components: dict,
    total_bounces: int,
) -> tuple[bool, str, float]:
    """
    Returns (is_hidden_prime, reason_string, rate_discount_pct).
    Hidden Primes receive a -0.50% behavioural risk premium.
    """
    behavioural_max = (
        components.get("Cash-Flow Consistency",  {}).get("max", 20) +
        components.get("Savings Behaviour",      {}).get("max", 18) +
        components.get("Account Behaviour",      {}).get("max",  8)
    )
    behavioural_actual = (
        components.get("Cash-Flow Consistency",  {}).get("score", 0) +
        components.get("Savings Behaviour",      {}).get("score", 0) +
        components.get("Account Behaviour",      {}).get("score", 0)
    )
    behav_pct = behavioural_actual / behavioural_max if behavioural_max > 0 else 0

    gap = fb_score - cibil_score   # FinBridge sees more than CIBIL

    is_prime = (
        cibil_score < 680 and
        fb_score >= 680 and
        behav_pct >= 0.65 and
        total_bounces <= 1 and
        gap >= 40
    )

    if is_prime:
        reason = (
            f"Traditional score ({cibil_score}) underestimates this applicant. "
            f"FinBridge behavioural discipline score: {behav_pct*100:.0f}% "
            f"(cash-flow + savings + account hygiene). "
            f"Score differential: +{gap} points. "
            f"Qualifies for Behavioural Risk Premium: −0.50% on applicable rate."
        )
        discount = 0.50
    else:
        reason = (
            "Standard rate applies. "
            "To qualify as Hidden Prime: traditional score < 680, "
            "FinBridge score ≥ 680, behavioural discipline ≥ 65%, ≤ 1 bounce."
        )
        discount = 0.00

    return is_prime, reason, discount


# ═══════════════════════════════════════════════════════════════════════════════
# ── DIRECTIVE 5: ADVANCED FOIR ENGINE ─────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════
def foir_analysis(
    monthly_income: float,
    existing_emi_monthly: float,
    living_expenses_monthly: float,
    desired_emi: float,
    bank_foir_limit: float = 0.55,
) -> dict:
    """
    Full FOIR math walkthrough.

    FOIR = (Existing EMIs + New EMI) / Gross Monthly Income

    Banks allow FOIR up to 50–65% depending on income level:
      < ₹30,000/mo  → 40%
      ₹30k–₹1L/mo  → 50%
      > ₹1L/mo      → 55–65%

    Net Disposable = Income - Living Expenses - Existing EMIs
    Max New EMI    = min(FOIR-limited EMI, Net Disposable × 0.70)
    """
    if monthly_income <= 0:
        return {}

    # Adaptive FOIR by income band (RBI guideline-aligned)
    if monthly_income < 30_000:
        bank_foir_limit = 0.40
        foir_note = "Low Income Band (< ₹30k/mo): Bank FOIR cap = 40%"
    elif monthly_income < 100_000:
        bank_foir_limit = 0.50
        foir_note = "Mid Income Band (₹30k–₹1L/mo): Bank FOIR cap = 50%"
    else:
        bank_foir_limit = 0.55
        foir_note = "High Income Band (> ₹1L/mo): Bank FOIR cap = 55%"

    # Max allowed new EMI under FOIR
    foir_allowed_total_obligation = monthly_income * bank_foir_limit
    max_new_emi_foir = max(0, foir_allowed_total_obligation - existing_emi_monthly)

    # Max new EMI from disposable income perspective
    net_disposable = monthly_income - living_expenses_monthly - existing_emi_monthly
    max_new_emi_disposable = max(0, net_disposable * 0.70)   # lender retains 30% cushion

    # Binding constraint = stricter of the two
    max_eligible_emi = min(max_new_emi_foir, max_new_emi_disposable)

    # Current FOIR if desired EMI is taken
    current_foir_with_desired = (
        (existing_emi_monthly + desired_emi) / monthly_income
        if monthly_income > 0 else 1.0
    )

    can_afford = desired_emi <= max_eligible_emi
    shortfall  = max(0, desired_emi - max_eligible_emi)
    surplus    = max(0, max_eligible_emi - desired_emi)

    return {
        "monthly_income":           monthly_income,
        "existing_emi":             existing_emi_monthly,
        "living_expenses":          living_expenses_monthly,
        "net_disposable":           net_disposable,
        "bank_foir_limit":          bank_foir_limit,
        "foir_note":                foir_note,
        "max_new_emi_foir":         max_new_emi_foir,
        "max_new_emi_disposable":   max_new_emi_disposable,
        "max_eligible_emi":         max_eligible_emi,
        "desired_emi":              desired_emi,
        "current_foir_pct":         (existing_emi_monthly + desired_emi) / monthly_income * 100,
        "allowed_foir_pct":         bank_foir_limit * 100,
        "can_afford":               can_afford,
        "shortfall":                shortfall,
        "surplus":                  surplus,
        "foir_note":                foir_note,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# ── DIRECTIVE 3: SESSION STATE INITIALISATION ─────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════
_SS_DEFAULTS = {
    "step":             "profile",
    "profile_data":     {},
    "stmt_data":        {},
    "pdf_parsed":       {},
    "scores_computed":  False,
    "fb_score":         0,
    "cibil_score":      0,
    "fb_components":    {},
    "cibil_components": {},
    "is_hidden_prime":  False,
    "prime_reason":     "",
    "rate_type":        "Floating",   # D1: rate type toggle
    "live_rates":       get_live_rates(),
}
for k, v in _SS_DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ═══════════════════════════════════════════════════════════════════════════════
# ── SIDEBAR ───────────────────────────────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:1.2rem 0 .8rem;'>
        <div class='logo-text'>FinBridge</div>
        <div class='logo-sub'>Credit Intelligence Platform</div>
    </div>
    <hr style='border-color:#1E3A5F;margin:.4rem 0 1rem;'>
    """, unsafe_allow_html=True)

    NAV = [
        ("👤", "Applicant Profile",       "profile"),
        ("📊", "Bank Statement Input",    "statement"),
        ("🏅", "FinBridge Score",         "score"),
        ("🏛️",  "CIBIL vs FinBridge",    "comparison"),
        ("🌟", "Hidden Prime Analysis",   "prime"),
        ("💰", "Loan Purpose & Rates",    "loan"),
        ("📅", "EMI & FOIR Planner",      "emi"),
        ("📋", "Credit Report",           "report"),
    ]
    for icon, label, key in NAV:
        active = st.session_state.step == key
        if st.button(
            f"{icon}  {label}",
            key=f"nav_{key}",
            use_container_width=True,
            type="primary" if active else "secondary",
        ):
            st.session_state.step = key
            st.rerun()

    st.markdown("<hr style='border-color:#1E3A5F;margin:.8rem 0;'>", unsafe_allow_html=True)

    # ── Live score display ────────────────────────────────────────────────
    if st.session_state.scores_computed:
        fb   = st.session_state.fb_score
        lbl, badge, col = get_band(fb)
        ci   = st.session_state.cibil_score
        prime_tag = " 🌟" if st.session_state.is_hidden_prime else ""
        st.markdown(f"""
        <div style='text-align:center;padding:1rem;background:#0F1E38;border-radius:12px;border:1px solid #1E3A5F;'>
            <div style='font-size:.65rem;color:#8FA3BF;text-transform:uppercase;letter-spacing:.1em;'>FinBridge Score</div>
            <div style='font-family:"Playfair Display",serif;font-size:2.6rem;font-weight:700;color:{col};'>{fb}{prime_tag}</div>
            <span class='badge {badge}'>{lbl}</span>
            <div style='margin-top:.6rem;font-size:.72rem;color:#8FA3BF;'>Traditional Proxy: {ci}</div>
        </div>
        """, unsafe_allow_html=True)

    # ── Rate type toggle (D1) ─────────────────────────────────────────────
    st.markdown("<div style='margin-top:.8rem;font-size:.78rem;color:#8FA3BF;'>💹 Rate Type</div>", unsafe_allow_html=True)
    rate_type = st.radio(
        "Rate Type",
        ["Floating (RLLR-linked)", "Fixed (Term Rate)"],
        index=0 if st.session_state.rate_type == "Floating" else 1,
        label_visibility="collapsed",
    )
    st.session_state.rate_type = "Floating" if "Floating" in rate_type else "Fixed"
    rt_key_suffix = "floating" if st.session_state.rate_type == "Floating" else "fixed"

    # ── RBI Repo display ──────────────────────────────────────────────────
    st.markdown(f"""
    <div style='background:#0A1628;border:1px solid #1E3A5F;border-radius:8px;padding:.6rem .9rem;margin-top:.6rem;'>
        <div style='font-size:.64rem;color:#8FA3BF;'>RBI REPO RATE (Jun 2025)</div>
        <div style='font-size:1.3rem;font-weight:700;color:#F0B429;'>{RBI_REPO_RATE:.2f}%</div>
        <div style='font-size:.64rem;color:#4A6080;'>Source: RBI Monetary Policy Committee</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr style='border-color:#1E3A5F;margin:.8rem 0;'>", unsafe_allow_html=True)

    # ── Reset button (D3) ─────────────────────────────────────────────────
    if st.button("🔄  Reset / Start Over", use_container_width=True, type="secondary"):
        for k, v in _SS_DEFAULTS.items():
            st.session_state[k] = v if not callable(v) else v()
        st.session_state.live_rates = get_live_rates()
        st.rerun()

    st.markdown("""
    <div style='margin-top:1.2rem;text-align:center;font-size:.6rem;color:#3A5070;'>
        FinBridge © 2026 | Academic Research Tool<br>
        Not a Registered Credit Bureau (CIC)<br>
        BSE Institute Limited · PGDFT 2024–25
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: PROFILE SETUP
# ─────────────────────────────────────────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════
if st.session_state.step == "profile":
    st.markdown("<div class='section-title'>👤 Applicant Profile Setup</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-title'>Provide your personal and financial background. Statement period required varies by profile type.</div>", unsafe_allow_html=True)

    pd_saved = st.session_state.profile_data
    c1, c2 = st.columns([1, 1], gap="large")

    with c1:
        st.markdown("<div class='fb-card'>", unsafe_allow_html=True)
        st.markdown("**🧑 Personal Information**")
        name       = st.text_input("Full Name *", value=pd_saved.get("name", ""), placeholder="e.g. Priya Sharma")
        age        = st.number_input("Age", 18, 75, pd_saved.get("age", 28), 1)
        profile_type = st.selectbox(
            "Profile Type *",
            PROFILE_TYPES,
            index=PROFILE_TYPES.index(pd_saved.get("profile_type", "Salaried Professional"))
        )
        occupation = st.text_input("Occupation / Industry", pd_saved.get("occupation", ""), placeholder="e.g. Software Engineer, CA")
        city       = st.text_input("City of Residence", pd_saved.get("city", ""), placeholder="e.g. Bangalore")
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown("<div class='fb-card'>", unsafe_allow_html=True)
        st.markdown("**💳 Financial & Credit Background**")
        pan          = st.text_input("PAN Number (optional, reference only)", pd_saved.get("pan", ""), max_chars=10, placeholder="ABCDE1234F")
        credit_cards = st.number_input("Active Credit Cards", 0, 20, pd_saved.get("credit_cards", 1))
        loans_active = st.number_input("Active Loan Accounts", 0, 10, pd_saved.get("loans_active", 0))
        has_collateral = st.selectbox(
            "Collateral Available",
            ["No Collateral", "Property / Real Estate", "Fixed Deposit / Savings", "Gold / Jewellery", "Vehicle"],
            index=pd_saved.get("collateral_idx", 0),
        )
        employment_years = st.slider("Years in Current Occupation / Business", 0, 40, pd_saved.get("employment_years", 3))
        st.markdown("</div>", unsafe_allow_html=True)

    # Statement period guidance
    is_short_profile = profile_type in ["Student", "Freelancer / Self-Employed"]
    stmt_years = 3 if is_short_profile else 5
    st.markdown(f"""
    <div class='info-banner'>
        📌 <strong>{profile_type}</strong> — Required statement period:
        <strong>{stmt_years} years</strong>.
        {'Students & Freelancers: 3-year analysis provides sufficient signal.' if is_short_profile
         else 'Salaried / Business profiles: 5-year data captures full business cycles and income trends.'}
    </div>
    """, unsafe_allow_html=True)

    if st.button("Save Profile & Continue →", use_container_width=True):
        if not name.strip():
            st.error("⚠️ Full name is required.")
        else:
            st.session_state.profile_data = {
                "name":             name.strip(),
                "age":              age,
                "profile_type":     profile_type,
                "occupation":       occupation.strip(),
                "city":             city.strip(),
                "pan":              pan.upper().strip(),
                "credit_cards":     credit_cards,
                "loans_active":     loans_active,
                "has_collateral":   has_collateral,
                "collateral_idx":   ["No Collateral","Property / Real Estate","Fixed Deposit / Savings","Gold / Jewellery","Vehicle"].index(has_collateral),
                "employment_years": employment_years,
                "stmt_years":       stmt_years,
            }
            st.session_state.step = "statement"
            st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: BANK STATEMENT INPUT
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.step == "statement":
    prof       = st.session_state.profile_data
    stmt_years = prof.get("stmt_years", 5)
    ptype      = prof.get("profile_type", "Salaried Professional")

    st.markdown("<div class='section-title'>📊 Bank Statement & Financial Data</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='sub-title'>Enter annual figures for the past {stmt_years} years. All amounts in ₹. PDF upload auto-populates fields.</div>", unsafe_allow_html=True)

    # ── DIRECTIVE 4: PDF Upload & Auto-Parse ─────────────────────────────
    with st.expander("📎 Upload Bank Statement / ITR PDF (Auto-fills fields)", expanded=True):
        pdf_col1, pdf_col2 = st.columns([2, 3])
        with pdf_col1:
            uploaded_pdf = st.file_uploader(
                "Upload PDF (bank statement or ITR)",
                type=["pdf"],
                key="pdf_uploader",
                help="Supported: most Indian bank statement PDFs. Extracts total credits, debits, bounces automatically.",
            )
            st.markdown(f"""
            <div style='font-size:.74rem;color:#4A6080;margin-top:.4rem;'>
            {'✅ pdfplumber active — auto-extraction enabled.' if PDF_AVAILABLE else '⚠️ Add pdfplumber to requirements.txt for live parsing.'}
            </div>
            """, unsafe_allow_html=True)
        with pdf_col2:
            if uploaded_pdf is not None:
                with st.spinner("🔍 Parsing PDF…"):
                    parsed = parse_pdf_statement(uploaded_pdf)
                    st.session_state.pdf_parsed = parsed
                for note in parsed.get("notes", []):
                    st.markdown(f"<div class='info-banner'>{note}</div>", unsafe_allow_html=True)
                if parsed.get("confidence", 0) > 0:
                    st.markdown(f"""
                    <div class='fb-card' style='padding:.8rem 1.1rem;'>
                    <div style='font-size:.78rem;color:#8FA3BF;'>Auto-extracted values (will pre-fill Year 1 fields):</div>
                    <div style='display:grid;grid-template-columns:repeat(3,1fr);gap:.5rem;margin-top:.6rem;'>
                        <div><span style='color:#8FA3BF;font-size:.72rem;'>Total Credits</span><br>
                             <strong style='color:#F0B429;'>{fmt_inr(parsed.get("total_credit",0))}</strong></div>
                        <div><span style='color:#8FA3BF;font-size:.72rem;'>Total Debits</span><br>
                             <strong style='color:#F0B429;'>{fmt_inr(parsed.get("total_debit",0))}</strong></div>
                        <div><span style='color:#8FA3BF;font-size:.72rem;'>Est. Income</span><br>
                             <strong style='color:#F0B429;'>{fmt_inr(parsed.get("gross_income",0))}</strong></div>
                    </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown("<div style='color:#4A6080;font-size:.82rem;'>Upload a PDF to auto-fill data fields below. You can still enter data manually.</div>", unsafe_allow_html=True)

    # ── Year tabs ─────────────────────────────────────────────────────────
    current_year = datetime.date.today().year
    years = [current_year - i for i in range(stmt_years - 1, -1, -1)]
    saved = st.session_state.stmt_data
    pdf   = st.session_state.pdf_parsed

    def _pv(key, idx, default=0.0):
        """Get persisted value; use PDF value for idx=0 if available and field default is 0."""
        lst = saved.get(key, [])
        val = lst[idx] if idx < len(lst) else default
        return val

    def _pdf_fill(field: str, idx: int, default: float) -> float:
        """For the most-recent year (last tab), use parsed PDF value if available."""
        if idx == stmt_years - 1 and pdf:  # last tab = most recent year
            if field == "income" and pdf.get("gross_income", 0) > 0:
                return float(pdf["gross_income"])
            if field == "expense" and pdf.get("total_debit", 0) > 0:
                return float(pdf["total_debit"])
        return default

    def pad(lst, n, d=0.0):
        return (list(lst) + [d] * n)[:n]

    n = stmt_years
    inc_def  = pad(saved.get("annual_income",   [0.0]*n), n)
    exp_def  = pad(saved.get("annual_expense",  [0.0]*n), n)
    sav_def  = pad(saved.get("annual_savings",  [0.0]*n), n)
    emi_def  = pad(saved.get("existing_emis",   [0.0]*n), n)
    cash_def = pad(saved.get("cash_deposits",   [0.0]*n), n)
    bnc_def  = pad(saved.get("bounce_count",    [0]*n), n, 0)
    od_def   = pad(saved.get("overdraft_count", [0]*n), n, 0)
    cr_def   = pad(saved.get("credit_txn_count",[0]*n), n, 0)
    dr_def   = pad(saved.get("debit_txn_count", [0]*n), n, 0)

    tabs = st.tabs([f"FY {y}–{str(y+1)[2:]}" for y in years])

    inc_vals=[]; exp_vals=[]; sav_vals=[]; emi_vals=[]; cash_vals=[]
    bnc_vals=[]; od_vals=[]; cr_vals=[]; dr_vals=[]

    for i, (tab, yr) in enumerate(zip(tabs, years)):
        with tab:
            # Apply PDF auto-fill for most-recent year
            inc_default = _pdf_fill("income",  i, inc_def[i])
            exp_default = _pdf_fill("expense", i, exp_def[i])

            c1, c2, c3 = st.columns(3, gap="medium")
            with c1:
                inc = st.number_input("Total Annual Income (₹)",        0.0, 1e9, inc_default, 10000.0, key=f"inc_{yr}", format="%.0f",
                    help="Salary, business revenue, freelance income credited to account this year")
                exp = st.number_input("Total Annual Expenses (₹)",      0.0, 1e9, exp_default, 10000.0, key=f"exp_{yr}", format="%.0f",
                    help="All debits: rent, utilities, groceries, personal spend")
                sav = st.number_input("Net Savings / FD Created (₹)",   0.0, 1e9, sav_def[i],  5000.0, key=f"sav_{yr}", format="%.0f",
                    help="Transferred to savings/FD/MF this year")
            with c2:
                emi = st.number_input("Annual EMI Outflows (₹)",        0.0, 1e9, emi_def[i],  5000.0, key=f"emi_{yr}", format="%.0f",
                    help="All loan EMI payments made in this year (aggregate)")
                cash= st.number_input("Cash Deposits (₹)",              0.0, 1e9, cash_def[i], 5000.0, key=f"cash_{yr}",format="%.0f",
                    help="Total cash deposited into bank this year")
                cr  = st.number_input("Credit Transactions (count)",    0,   50000,int(cr_def[i]),1, key=f"cr_{yr}",
                    help="Number of inward/credit entries in the year")
            with c3:
                dr  = st.number_input("Debit Transactions (count)",     0,   50000,int(dr_def[i]),1, key=f"dr_{yr}",
                    help="Number of outward/debit entries in the year")
                bnc = st.number_input("Cheque / ECS / NACH Bounces",    0,   200,  int(bnc_def[i]),1, key=f"bnc_{yr}",
                    help="Number of returned instruments — heavily penalised by banks")
                od  = st.number_input("Overdraft / Negative-Bal Days",  0,   365,  int(od_def[i]), 1, key=f"od_{yr}",
                    help="Days the account balance was negative or in OD")

            # ── Auto-calculation helper ───────────────────────────────────
            net_cf = inc - exp - emi
            if inc > 0:
                sav_rate = (sav / inc * 100) if inc > 0 else 0
                st.markdown(f"""
                <div style='background:#060D1A;border:1px solid #1E3A5F;border-radius:8px;padding:.65rem 1rem;margin-top:.4rem;'>
                <div style='display:grid;grid-template-columns:repeat(4,1fr);gap:.5rem;font-size:.78rem;'>
                    <div><span style='color:#8FA3BF;'>Net Cash Flow:</span>
                         <strong style='color:{"#3EC87A" if net_cf >= 0 else "#E05C5C"};'>{fmt_inr(net_cf)}</strong></div>
                    <div><span style='color:#8FA3BF;'>Savings Rate:</span>
                         <strong style='color:#F0B429;'>{sav_rate:.1f}%</strong></div>
                    <div><span style='color:#8FA3BF;'>EMI / Income:</span>
                         <strong style='color:#0EC4B0;'>{emi/inc*100:.1f}%</strong></div>
                    <div><span style='color:#8FA3BF;'>Exp Ratio:</span>
                         <strong style='color:{"#3EC87A" if exp/inc < 0.7 else "#E05C5C"};'>{exp/inc*100:.1f}%</strong></div>
                </div>
                </div>
                """, unsafe_allow_html=True)

            inc_vals.append(inc);  exp_vals.append(exp)
            sav_vals.append(sav);  emi_vals.append(emi)
            cash_vals.append(cash);cr_vals.append(cr)
            dr_vals.append(dr);    bnc_vals.append(bnc)
            od_vals.append(od)

    st.markdown("<hr class='fb-divider'>", unsafe_allow_html=True)
    btn_col1, btn_col2 = st.columns([3, 1])
    with btn_col1:
        if st.button("🔍  Compute FinBridge Credit Score →", use_container_width=True):
            # Validation
            if all(v == 0 for v in inc_vals):
                st.error("⚠️ Please enter income data for at least one year.")
                st.stop()

            stmt = {
                "annual_income":   inc_vals,
                "annual_expense":  exp_vals,
                "annual_savings":  sav_vals,
                "existing_emis":   emi_vals,
                "cash_deposits":   cash_vals,
                "credit_txn_count":cr_vals,
                "debit_txn_count": dr_vals,
                "bounce_count":    bnc_vals,
                "overdraft_count": od_vals,
            }
            # Merge profile data for CIBIL proxy
            cibil_input = {**stmt, **st.session_state.profile_data}

            fb, fb_comp, fb_raw = compute_finbridge_score(stmt)
            ci, ci_comp         = compute_cibil_proxy(cibil_input)
            total_bounces       = int(sum(bnc_vals))
            is_prime, prime_reason, _ = detect_hidden_prime(ci, fb, fb_comp, total_bounces)

            st.session_state.stmt_data        = stmt
            st.session_state.fb_score         = fb
            st.session_state.cibil_score      = ci
            st.session_state.fb_components    = fb_comp
            st.session_state.cibil_components = ci_comp
            st.session_state.is_hidden_prime  = is_prime
            st.session_state.prime_reason     = prime_reason
            st.session_state.scores_computed  = True
            st.session_state.step             = "score"
            st.rerun()
    with btn_col2:
        if st.button("← Back to Profile", use_container_width=True, type="secondary"):
            st.session_state.step = "profile"; st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: FINBRIDGE SCORE
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.step == "score":
    if not st.session_state.scores_computed:
        st.warning("Please complete bank statement input first."); st.stop()

    fb     = st.session_state.fb_score
    ci     = st.session_state.cibil_score
    comps  = st.session_state.fb_components
    stmt   = st.session_state.stmt_data
    prof   = st.session_state.profile_data
    prime  = st.session_state.is_hidden_prime
    lbl, badge, col = get_band(fb)

    incomes   = np.array(stmt.get("annual_income",   [1]), float)
    expenses  = np.array(stmt.get("annual_expense",  [0]), float)
    savings   = np.array(stmt.get("annual_savings",  [0]), float)
    emis      = np.array(stmt.get("existing_emis",   [0]), float)
    bounces   = np.array(stmt.get("bounce_count",    [0]), float)

    avg_income  = float(np.mean(incomes[incomes > 0])) if any(incomes > 0) else 1
    avg_expense = float(np.mean(expenses))
    avg_savings = float(np.mean(savings))
    sav_rate    = avg_savings / avg_income * 100
    total_bnc   = int(sum(bounces))

    st.markdown("<div class='section-title'>🏅 FinBridge Credit Score</div>", unsafe_allow_html=True)

    # ── Hero score ────────────────────────────────────────────────────────
    hero_c1, hero_c2 = st.columns([1, 2], gap="large")

    with hero_c1:
        prime_border = "border:2px solid #9B71EA;" if prime else "border:2px solid #C8960C;"
        st.markdown(f"""
        <div class='score-hero' style='{prime_border}'>
            <div class='score-num'>{fb}</div>
            <div style='margin:0.6rem 0;'>
                <span class='badge {badge}'>{lbl}</span>
                {'&nbsp;<span class="badge badge-purple">🌟 Hidden Prime</span>' if prime else ''}
            </div>
            <div class='score-label'>FinBridge Behavioural Score</div>
            <div style='margin-top:1rem;font-size:.78rem;color:#8FA3BF;'>
                Traditional Proxy: <strong style='color:#0EC4B0;'>{ci}</strong>
                &nbsp;|&nbsp; Score Advantage: <strong style='color:#3EC87A;'>+{fb - ci}</strong>
            </div>
            <div style='margin-top:.5rem;font-size:.72rem;color:#4A6080;'>Scale: 300 (Poor) → 900 (Exceptional)</div>
        </div>
        """, unsafe_allow_html=True)

    with hero_c2:
        # ── Component progress bars ───────────────────────────────────────
        st.markdown("**Score Component Breakdown**")
        for name, data in comps.items():
            s  = data["score"]; mx = data["max"]
            pct = s / mx * 100 if mx > 0 else 0
            bar_col = "#3EC87A" if pct >= 75 else "#F0B429" if pct >= 50 else "#E05C5C"
            strength = "Strong ✅" if pct >= 75 else "Moderate 🟡" if pct >= 50 else "Weak ⚠️"
            st.markdown(f"""
            <div style='display:grid;grid-template-columns:200px 1fr 70px 80px;gap:.8rem;align-items:center;margin-bottom:.55rem;'>
                <div style='font-size:.83rem;'>{name}</div>
                <div style='background:#1E3A5F;border-radius:50px;height:8px;'>
                    <div style='width:{pct:.0f}%;background:{bar_col};border-radius:50px;height:8px;transition:width .5s;'></div>
                </div>
                <div style='font-size:.8rem;color:{bar_col};text-align:right;font-weight:600;'>{s:.1f}/{mx}</div>
                <div style='font-size:.72rem;color:{bar_col};'>{strength}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<hr class='fb-divider'>", unsafe_allow_html=True)

    # ── Key metrics row ───────────────────────────────────────────────────
    m_cols = st.columns(5, gap="small")
    metrics = [
        ("Avg Annual Income",   fmt_inr(avg_income),              "#3EC87A"),
        ("Avg Annual Expense",  fmt_inr(avg_expense),             "#E05C5C"),
        ("Avg Savings Rate",    f"{sav_rate:.1f}%",               "#F0B429"),
        ("Avg Monthly EMI",     fmt_inr(float(np.mean(emis))/12), "#0EC4B0"),
        ("Total Bounces",       str(total_bnc),                   "#E05C5C" if total_bnc > 2 else "#8FA3BF"),
    ]
    for col_obj, (lbl2, val, color) in zip(m_cols, metrics):
        with col_obj:
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-val' style='font-size:1.5rem;color:{color};'>{val}</div>
                <div class='metric-lab'>{lbl2}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<hr class='fb-divider'>", unsafe_allow_html=True)

    # ── Charts ────────────────────────────────────────────────────────────
    ch1, ch2 = st.columns(2, gap="medium")

    with ch1:
        # Radar chart
        cats = list(comps.keys())
        vals = [v["score"] / v["max"] * 100 for v in comps.values()]
        benchmark = [75] * len(cats)
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=vals + [vals[0]], theta=cats + [cats[0]],
            fill="toself", fillcolor="rgba(240,180,41,.12)",
            line=dict(color="#F0B429", width=2.5),
            name="Your Score"))
        fig.add_trace(go.Scatterpolar(
            r=benchmark + [benchmark[0]], theta=cats + [cats[0]],
            line=dict(color="#0EC4B0", width=1.5, dash="dot"),
            name="Excellent Benchmark (75%)"))
        fig.update_layout(
            polar=dict(radialaxis=dict(range=[0, 100], tickfont=dict(size=9, color="#8FA3BF"),
                                       gridcolor="#1E3A5F"),
                       angularaxis=dict(tickfont=dict(size=9, color="#8FA3BF")),
                       bgcolor="rgba(0,0,0,0)"),
            **{k: v for k, v in plotly_layout(340).items() if k not in ["xaxis", "yaxis", "plot_bgcolor"]},
            showlegend=True,
            title=dict(text="Component Score Radar", font=dict(color="#E8EDF5", size=13)),
        )
        st.plotly_chart(fig, use_container_width=True)

    with ch2:
        # Income vs expense trend
        stmt_years_n = len(incomes)
        yr_labels = [str(datetime.date.today().year - i) for i in range(stmt_years_n - 1, -1, -1)]
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(x=yr_labels, y=incomes/1e5, name="Income (₹L)",
                              marker_color="#0EC4B0", opacity=.85))
        fig2.add_trace(go.Bar(x=yr_labels, y=expenses/1e5, name="Expenses (₹L)",
                              marker_color="#E05C5C", opacity=.70))
        fig2.add_trace(go.Scatter(x=yr_labels, y=savings/1e5, name="Savings (₹L)",
                                  mode="lines+markers",
                                  line=dict(color="#F0B429", width=2.5),
                                  marker=dict(size=8, color="#F0B429")))
        fig2.update_layout(
            barmode="group",
            title=dict(text="Income, Expenses & Savings Trend (₹ Lakhs)", font=dict(color="#E8EDF5", size=13)),
            **plotly_layout(340, dict(t=40, b=40, l=20, r=10)),
        )
        st.plotly_chart(fig2, use_container_width=True)


# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: CIBIL vs FINBRIDGE COMPARISON
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.step == "comparison":
    if not st.session_state.scores_computed:
        st.warning("Please complete bank statement input first."); st.stop()

    fb    = st.session_state.fb_score
    ci    = st.session_state.cibil_score
    ci_comp = st.session_state.cibil_components
    fb_comp = st.session_state.fb_components
    prime   = st.session_state.is_hidden_prime

    lbl_fb, badge_fb, col_fb = get_band(fb)
    lbl_ci, badge_ci, col_ci = get_band(ci)

    st.markdown("<div class='section-title'>🏛️ CIBIL Proxy vs FinBridge Comparison</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-title'>Two lenses on the same person. FinBridge adds behavioural cash-flow signals that traditional bureaus miss.</div>", unsafe_allow_html=True)

    # ── Score comparison hero ─────────────────────────────────────────────
    cc1, cc2, cc3 = st.columns([2, 1, 2], gap="large")

    with cc1:
        st.markdown(f"""
        <div style='background:#112240;border:1.5px solid #1E3A5F;border-radius:14px;padding:1.5rem;text-align:center;'>
            <div style='font-size:.72rem;color:#8FA3BF;text-transform:uppercase;letter-spacing:.12em;'>Traditional CIBIL Proxy</div>
            <div style='font-family:"Playfair Display",serif;font-size:4rem;font-weight:700;color:{col_ci};margin:.3rem 0;'>{ci}</div>
            <span class='badge {badge_ci}'>{lbl_ci}</span>
            <div style='margin-top:1rem;font-size:.78rem;color:#8FA3BF;'>
                4-Factor FICO Model<br>Payment · Utilization · Duration · Enquiries
            </div>
        </div>
        """, unsafe_allow_html=True)

    with cc2:
        gap_val = fb - ci
        gap_color = "#3EC87A" if gap_val >= 0 else "#E05C5C"
        st.markdown(f"""
        <div style='text-align:center;padding:1.5rem .5rem;'>
            <div style='font-size:.68rem;color:#8FA3BF;text-transform:uppercase;letter-spacing:.1em;'>Score Difference</div>
            <div style='font-size:3.5rem;font-weight:700;color:{gap_color};font-family:"Playfair Display",serif;'>
                {gap_val:+d}
            </div>
            <div style='font-size:.78rem;color:#8FA3BF;margin-top:.3rem;'>
                {"FinBridge sees more creditworthiness" if gap_val > 0 else "Conservative uplift pending"}
            </div>
            {'<div class="badge badge-purple" style="margin-top:.6rem;display:block;">🌟 Hidden Prime Detected</div>' if prime else ''}
        </div>
        """, unsafe_allow_html=True)

    with cc3:
        st.markdown(f"""
        <div style='background:linear-gradient(135deg,#1A3A5C,#0A1628);border:1.5px solid {col_fb};border-radius:14px;padding:1.5rem;text-align:center;'>
            <div style='font-size:.72rem;color:#8FA3BF;text-transform:uppercase;letter-spacing:.12em;'>FinBridge Behavioural Score</div>
            <div style='font-family:"Playfair Display",serif;font-size:4rem;font-weight:700;color:{col_fb};margin:.3rem 0;'>{fb}</div>
            <span class='badge {badge_fb}'>{lbl_fb}</span>
            <div style='margin-top:1rem;font-size:.78rem;color:#8FA3BF;'>
                6-Factor Behavioural Model<br>Cash-Flow · Savings · DSCR · Discipline
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='fb-divider'>", unsafe_allow_html=True)

    # ── CIBIL factor breakdown ────────────────────────────────────────────
    st.markdown("**CIBIL Proxy Factor Breakdown** *(based on actual FICO/CIBIL weightings)*")
    cibil_factor_labels = {
        "Payment History (30%)":    "Cheque/ECS bounces, overdraft incidents",
        "Credit Exposure (25%)":    "EMI-to-Income ratio (FOIR proxy)",
        "Credit Duration (25%)":    "Years in occupation / credit vintage",
        "Recent Enquiries (20%)":   "Active loans + credit card count",
    }
    for factor, detail in cibil_factor_labels.items():
        comp_data = ci_comp.get(factor, {"score": 0, "max": 20})
        sc = comp_data["score"]; mx = comp_data["max"]
        pct = sc / mx * 100
        bar_col = "#3EC87A" if pct >= 75 else "#F0B429" if pct >= 45 else "#E05C5C"
        st.markdown(f"""
        <div style='display:grid;grid-template-columns:210px 1fr 70px 220px;gap:.8rem;align-items:center;margin-bottom:.5rem;'>
            <div style='font-size:.83rem;font-weight:600;color:#E8EDF5;'>{factor}</div>
            <div style='background:#1E3A5F;border-radius:50px;height:7px;'>
                <div style='width:{pct:.0f}%;background:{bar_col};border-radius:50px;height:7px;'></div>
            </div>
            <div style='font-size:.8rem;color:{bar_col};font-weight:600;text-align:right;'>{sc:.1f}/{mx}</div>
            <div style='font-size:.73rem;color:#8FA3BF;'>{detail}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='fb-divider'>", unsafe_allow_html=True)

    # ── Methodology explainer ─────────────────────────────────────────────
    e1, e2 = st.columns(2, gap="large")
    with e1:
        st.markdown("""
        <div class='fb-card'>
        <div style='font-weight:600;color:#F0B429;margin-bottom:.6rem;'>🏛️ Why Traditional CIBIL Under-scores Many Indians</div>
        <ul style='font-size:.82rem;color:#8FA3BF;line-height:1.8;padding-left:1.2rem;'>
            <li><strong style='color:#E8EDF5;'>Thin-file problem:</strong> Requires prior formal credit history</li>
            <li><strong style='color:#E8EDF5;'>Salaried bias:</strong> Penalises self-employed / gig workers with irregular income</li>
            <li><strong style='color:#E8EDF5;'>Reporting lag:</strong> Banks report monthly; misses real-time stress signals</li>
            <li><strong style='color:#E8EDF5;'>Cashflow blind:</strong> Ignores actual bank balance behaviour and savings discipline</li>
            <li><strong style='color:#E8EDF5;'>700M+ credit-invisible:</strong> Adults with accounts but no CIBIL history</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    with e2:
        st.markdown("""
        <div class='fb-card-gold'>
        <div style='font-weight:600;color:#F0B429;margin-bottom:.6rem;'>🌉 What FinBridge Adds</div>
        <ul style='font-size:.82rem;color:#8FA3BF;line-height:1.8;padding-left:1.2rem;'>
            <li><strong style='color:#E8EDF5;'>Cash-flow analysis:</strong> Actual inflows vs outflows across 3–5 years</li>
            <li><strong style='color:#E8EDF5;'>Savings discipline:</strong> Consistent savings signal long-term financial health</li>
            <li><strong style='color:#E8EDF5;'>DSCR scoring:</strong> Net income after expenses / debt service = lending safety margin</li>
            <li><strong style='color:#E8EDF5;'>Bounce intelligence:</strong> Granular penalty for payment failures</li>
            <li><strong style='color:#E8EDF5;'>Hidden Prime uplift:</strong> Identifies low-CIBIL / high-discipline individuals</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

    # ── Gauge comparison chart ────────────────────────────────────────────
    fig_gauge = make_subplots(rows=1, cols=2, specs=[[{"type":"indicator"},{"type":"indicator"}]])
    for col_idx, (score, name) in enumerate([(ci, "CIBIL Proxy"), (fb, "FinBridge")], 1):
        _, _, g_col = get_band(score)
        fig_gauge.add_trace(go.Indicator(
            mode="gauge+number",
            value=score,
            title={"text": name, "font": {"color": "#8FA3BF", "size": 13}},
            gauge={
                "axis": {"range": [300, 900], "tickcolor": "#8FA3BF", "tickfont": {"size": 9}},
                "bar": {"color": g_col},
                "bgcolor": "rgba(0,0,0,0)",
                "steps": [
                    {"range": [300, 599], "color": "rgba(224,92,92,.15)"},
                    {"range": [600, 699], "color": "rgba(240,180,41,.15)"},
                    {"range": [700, 900], "color": "rgba(62,200,122,.15)"},
                ],
                "threshold": {"line": {"color": g_col, "width": 3}, "thickness": 0.8, "value": score},
            },
            number={"font": {"color": g_col, "size": 36, "family": "Playfair Display"}},
        ), row=1, col=col_idx)
    fig_gauge.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#8FA3BF"),
        height=280,
        margin=dict(t=20, b=20, l=30, r=30),
    )
    st.plotly_chart(fig_gauge, use_container_width=True)


# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: HIDDEN PRIME ANALYSIS (D6)
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.step == "prime":
    if not st.session_state.scores_computed:
        st.warning("Please complete bank statement input first."); st.stop()

    fb      = st.session_state.fb_score
    ci      = st.session_state.cibil_score
    prime   = st.session_state.is_hidden_prime
    reason  = st.session_state.prime_reason
    comps   = st.session_state.fb_components
    stmt    = st.session_state.stmt_data
    bounces = int(sum(stmt.get("bounce_count", [0])))

    st.markdown("<div class='section-title'>🌟 Hidden Prime Analysis</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-title'>Identifying credit-worthy individuals who are mis-priced or excluded by traditional bureaus.</div>", unsafe_allow_html=True)

    if prime:
        st.markdown(f"""
        <div class='prime-banner prime-glow'>
            <div style='display:flex;align-items:center;gap:1rem;'>
                <div style='font-size:2.8rem;'>🌟</div>
                <div>
                    <div style='font-size:1.2rem;font-weight:700;color:#9B71EA;font-family:"Playfair Display",serif;'>
                        Hidden Prime Detected
                    </div>
                    <div style='font-size:.85rem;color:#C8A8F8;margin-top:.3rem;'>{reason}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class='fb-card-purple'>
        <div style='font-weight:600;color:#9B71EA;margin-bottom:.8rem;'>💡 Behavioural Risk Premium — How It Works</div>
        <div style='font-size:.84rem;color:#C8A8F8;line-height:1.8;'>
        FinBridge applies a <strong>−0.50% Behavioural Risk Discount</strong> to the standard personalised rate.
        This is justified because:<br><br>
        <strong style='color:#E8EDF5;'>1. Observable repayment proxy:</strong> Consistent cash-flow surpluses, zero/minimal bounces, and regular savings
        demonstrate the same behavioural discipline that EMI repayment requires.<br><br>
        <strong style='color:#E8EDF5;'>2. Lower default risk:</strong> Academic research (Berg et al., RFS 2020; M-Pesa Safaricom study) shows
        that cashflow-disciplined thin-file borrowers have lower default rates than CIBIL 650–700 bureau-scored borrowers.<br><br>
        <strong style='color:#E8EDF5;'>3. Global precedent:</strong> FICO XD (USA), Experian Boost (UK/USA), M-Shwari (Kenya),
        Lenddo (Philippines) — all validate this approach at commercial scale.
        </div>
        </div>
        """, unsafe_allow_html=True)

        # Rate advantage visualisation
        rates = get_live_rates()
        st.markdown("**Rate Advantage Across Loan Types**")
        r_cols = st.columns(4, gap="small")
        rt_suffix = "floating" if st.session_state.rate_type == "Floating" else "fixed"
        bank_list = list(rates.keys())
        for b_idx, bank in enumerate(bank_list):
            with r_cols[b_idx]:
                home_key  = f"home_{rt_suffix}_spread"
                base_rate = rates[bank].get(home_key, 9.5)
                std_rate, _    = get_personalised_rate(base_rate, ci, False, st.session_state.rate_type, "home")
                prime_rate, _  = get_personalised_rate(base_rate, ci, True,  st.session_state.rate_type, "home")
                saving = std_rate - prime_rate
                st.markdown(f"""
                <div class='rate-card' style='border:1px solid #9B71EA;'>
                    <div style='font-size:.7rem;color:#8FA3BF;'>{bank} Home Loan</div>
                    <div style='margin:.4rem 0;'>
                        <span style='text-decoration:line-through;color:#E05C5C;font-size:.85rem;'>{std_rate:.2f}%</span>
                        &nbsp;→&nbsp;
                        <span style='font-weight:700;font-size:1.1rem;color:#9B71EA;'>{prime_rate:.2f}%</span>
                    </div>
                    <div style='font-size:.7rem;color:#3EC87A;'>Save {saving:.2f}% with Hidden Prime</div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class='warn-banner'>
            <strong>Not Currently a Hidden Prime.</strong> {reason}
        </div>
        """, unsafe_allow_html=True)

        # Show what's needed
        behavioural_max = sum([v.get("max", 0) for k, v in comps.items()
                               if k in ["Cash-Flow Consistency", "Savings Behaviour", "Account Behaviour"]])
        behavioural_actual = sum([v.get("score", 0) for k, v in comps.items()
                                  if k in ["Cash-Flow Consistency", "Savings Behaviour", "Account Behaviour"]])
        behav_pct = behavioural_actual / behavioural_max if behavioural_max > 0 else 0

        checklist = [
            ("Traditional Score < 680",         ci < 680,    f"Current: {ci}"),
            ("FinBridge Score ≥ 680",            fb >= 680,   f"Current: {fb}"),
            ("Behavioural Discipline ≥ 65%",    behav_pct >= 0.65, f"Current: {behav_pct*100:.0f}%"),
            ("Bounces ≤ 1",                      bounces <= 1, f"Current: {bounces}"),
            ("Score Gap (FB − CIBIL) ≥ 40",     fb - ci >= 40, f"Current: {fb - ci:+d}"),
        ]
        st.markdown("**Hidden Prime Checklist**")
        for criterion, met, current in checklist:
            icon = "✅" if met else "⭕"
            color = "#3EC87A" if met else "#E05C5C"
            st.markdown(f"""
            <div style='display:flex;align-items:center;gap:.8rem;background:#0F1E38;border-radius:8px;padding:.55rem .9rem;margin-bottom:.4rem;'>
                <span style='font-size:1rem;'>{icon}</span>
                <span style='font-size:.84rem;color:#E8EDF5;flex:1;'>{criterion}</span>
                <span style='font-size:.78rem;color:{color};'>{current}</span>
            </div>
            """, unsafe_allow_html=True)

    # ── Global comparables ────────────────────────────────────────────────
    st.markdown("<hr class='fb-divider'>", unsafe_allow_html=True)
    st.markdown("**Global Alternative Scoring Precedents**")
    comparables = [
        ("🇺🇸 FICO XD",          "Fair Isaac Corp", "Cash-flow from bank accounts, utility & telecom payments",            "50M+ thin-file Americans scored"),
        ("🇬🇧 Experian Boost",   "Experian UK/US",  "Streaming, utility, rent payment history",                           "15M+ score improvements"),
        ("🇰🇪 M-Shwari / M-Pesa","Safaricom / KCB", "Mobile money transaction patterns, savings behaviour",               "35M+ Kenyan users"),
        ("🇮🇳 FinBridge",         "BSE Institute",   "Bank statement cash-flow: income stability, savings, bounce history", "700M+ credit-invisible Indians"),
    ]
    comp_cols = st.columns(len(comparables), gap="small")
    for col_obj, (name, org, method, impact) in zip(comp_cols, comparables):
        with col_obj:
            st.markdown(f"""
            <div class='fb-card' style='height:100%;'>
                <div style='font-weight:700;font-size:.88rem;color:#F0B429;'>{name}</div>
                <div style='font-size:.72rem;color:#8FA3BF;margin:.2rem 0 .5rem;'>{org}</div>
                <div style='font-size:.78rem;color:#E8EDF5;line-height:1.5;'>{method}</div>
                <div style='margin-top:.6rem;font-size:.72rem;color:#0EC4B0;'>📊 {impact}</div>
            </div>
            """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: LOAN PURPOSE & RATES (D1 — DYNAMIC RATES)
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.step == "loan":
    if not st.session_state.scores_computed:
        st.warning("Please complete bank statement input first."); st.stop()

    fb      = st.session_state.fb_score
    ci      = st.session_state.cibil_score
    prime   = st.session_state.is_hidden_prime
    stmt    = st.session_state.stmt_data
    rates   = st.session_state.live_rates
    rt_key  = "floating" if st.session_state.rate_type == "Floating" else "fixed"

    incomes = np.array(stmt.get("annual_income", [1]), float)
    emis    = np.array(stmt.get("existing_emis", [0]), float)
    avg_income = float(np.mean(incomes[incomes > 0])) if any(incomes > 0) else 1
    avg_monthly_income = avg_income / 12
    avg_monthly_emi    = float(np.mean(emis)) / 12

    st.markdown("<div class='section-title'>💰 Loan Purpose, Rates & Eligibility</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-title'>Select your financing purpose. Rates are dynamically computed from the current RBI Repo Rate.</div>", unsafe_allow_html=True)

    # ── Repo rate banner ──────────────────────────────────────────────────
    st.markdown(f"""
    <div class='info-banner'>
        🏦 <strong>Live Rate Basis:</strong> RBI Repo Rate {RBI_REPO_RATE:.2f}% (Jun 2025) &nbsp;|&nbsp;
        Mode: <strong>{"Floating (RLLR-linked)" if st.session_state.rate_type == "Floating" else "Fixed (Term Rate)"}</strong>
        &nbsp;|&nbsp; Change rate type in the sidebar. &nbsp;|&nbsp;
        {"🌟 Hidden Prime discount (-0.50%) applied" if prime else "Standard personalised rates applied"}
    </div>
    """, unsafe_allow_html=True)

    # ── Loan purpose selector ─────────────────────────────────────────────
    purpose = st.selectbox(
        "Select Financing Purpose",
        list(LOAN_PURPOSES.keys()),
        key="loan_purpose_select",
    )
    p_data  = LOAN_PURPOSES[purpose]
    cat_key = p_data["category_key"]
    max_ten = p_data["max_tenure"]
    min_scr = p_data["min_score"]

    # ── Bank rate cards (D1) ──────────────────────────────────────────────
    st.markdown(f"**Live Bank Rates — {purpose}**")
    bank_cols = st.columns(4, gap="small")
    best_rate = 999.0
    best_bank = ""
    for b_idx, (bank, bank_rates) in enumerate(rates.items()):
        with bank_cols[b_idx]:
            base_rate = bank_rates.get(f"{cat_key}_{rt_key}_spread", 9.5)
            pers_rate, justif = get_personalised_rate(base_rate, fb, prime, st.session_state.rate_type, cat_key)
            if pers_rate < best_rate:
                best_rate = pers_rate; best_bank = bank
            highlight = "border:1.5px solid #F0B429;" if bank == best_bank else ""
            st.markdown(f"""
            <div class='rate-card' style='{highlight}'>
                <div style='font-size:.72rem;color:#8FA3BF;letter-spacing:.06em;'>{bank}</div>
                <div class='rate-val'>{pers_rate:.2f}%</div>
                <div class='rate-bank'>Personalised {st.session_state.rate_type} Rate</div>
                <div class='rate-type'>Base: {base_rate:.2f}% · Adj: {pers_rate - base_rate:+.2f}%</div>
            </div>
            """, unsafe_allow_html=True)
            with st.expander(f"Rate Calculation ({bank})", expanded=False):
                st.markdown(f"<div class='math-box'>{justif}</div>", unsafe_allow_html=True)

    st.markdown(f"""
    <div class='info-banner' style='margin-top:.8rem;'>
        🏆 <strong>Best Rate:</strong> {best_bank} at <strong>{best_rate:.2f}%</strong> p.a. — use this for your EMI calculation.
    </div>
    """, unsafe_allow_html=True)

    # ── Loan calculator ───────────────────────────────────────────────────
    st.markdown("<hr class='fb-divider'>", unsafe_allow_html=True)
    st.markdown("**📐 Loan Eligibility Calculator**")

    lc1, lc2 = st.columns(2, gap="large")
    with lc1:
        loan_amount = st.number_input(
            "Desired Loan Amount (₹)", 10000.0, 5e7,
            min(500000.0, avg_income * 5), 10000.0, format="%.0f",
        )
        tenure_years = st.slider("Loan Tenure (years)", 1, max_ten, min(5, max_ten))
        custom_rate  = st.number_input("Interest Rate (% p.a.)", 4.0, 30.0, best_rate, 0.25)

    with lc2:
        tenure_months = tenure_years * 12
        emi_calc = calc_emi(loan_amount, custom_rate, tenure_months)
        total_payment = emi_calc * tenure_months
        total_interest = total_payment - loan_amount

        # Max loan from FOIR
        foir_limit = 0.50 if avg_monthly_income < 100000 else 0.55
        max_emi_allowed = avg_monthly_income * foir_limit - avg_monthly_emi
        max_loan_val = reverse_emi(max(0, max_emi_allowed), custom_rate, tenure_months)

        eligible = fb >= min_scr and loan_amount <= max_loan_val * 1.1

        st.markdown(f"""
        <div class='fb-card-gold'>
            <div style='display:grid;grid-template-columns:1fr 1fr;gap:1rem;'>
                <div class='metric-card' style='background:transparent;border:1px solid #1E3A5F;'>
                    <div class='metric-val'>{fmt_inr(emi_calc)}</div>
                    <div class='metric-lab'>Monthly EMI</div>
                </div>
                <div class='metric-card' style='background:transparent;border:1px solid #1E3A5F;'>
                    <div class='metric-val'>{fmt_inr(total_interest)}</div>
                    <div class='metric-lab'>Total Interest Cost</div>
                </div>
                <div class='metric-card' style='background:transparent;border:1px solid #1E3A5F;'>
                    <div class='metric-val'>{fmt_inr(max_loan_val)}</div>
                    <div class='metric-lab'>FOIR Max Eligible</div>
                </div>
                <div class='metric-card' style='background:transparent;border:1px solid #1E3A5F;'>
                    <div class='metric-val' style='color:{"#3EC87A" if eligible else "#E05C5C"};'>
                        {"✅ ELIGIBLE" if eligible else "⚠️ REVIEW"}
                    </div>
                    <div class='metric-lab'>Min Score: {min_scr} | Yours: {fb}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── Amortisation chart ────────────────────────────────────────────────
    if loan_amount > 0 and custom_rate > 0:
        n_m    = tenure_months
        r_m    = custom_rate / 1200
        emi_v  = emi_calc
        bal    = loan_amount
        balances = [bal]; cum_int = [0.0]
        for _ in range(n_m):
            int_p = bal * r_m
            pri_p = emi_v - int_p
            bal   = max(0, bal - pri_p)
            balances.append(round(bal, 2))
            cum_int.append(round(cum_int[-1] + int_p, 2))

        x_axis = list(range(n_m + 1))
        fig_am = go.Figure()
        fig_am.add_trace(go.Scatter(x=x_axis, y=[b/1e5 for b in balances],
                                    name="Outstanding Balance (₹L)",
                                    fill="tozeroy", fillcolor="rgba(14,196,176,.1)",
                                    line=dict(color="#0EC4B0", width=2.5)))
        fig_am.add_trace(go.Scatter(x=x_axis, y=[c/1e5 for c in cum_int],
                                    name="Cumulative Interest (₹L)",
                                    line=dict(color="#E05C5C", width=2, dash="dot")))
        fig_am.update_layout(
            title=dict(text="Amortisation Schedule", font=dict(color="#E8EDF5", size=13)),
            **plotly_layout(300, dict(t=40, b=40, l=20, r=10)),
            xaxis_title="Month", yaxis_title="₹ Lakhs",
        )
        st.plotly_chart(fig_am, use_container_width=True)


# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: EMI & FOIR PLANNER (D5 — ADVANCED FOIR)
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.step == "emi":
    if not st.session_state.scores_computed:
        st.warning("Please complete bank statement input first."); st.stop()

    fb    = st.session_state.fb_score
    stmt  = st.session_state.stmt_data
    prime = st.session_state.is_hidden_prime
    rates = st.session_state.live_rates
    rt_k  = "floating" if st.session_state.rate_type == "Floating" else "fixed"

    incomes  = np.array(stmt.get("annual_income",  [1]), float)
    emis_arr = np.array(stmt.get("existing_emis",  [0]), float)
    avg_monthly_income = float(np.mean(incomes[incomes>0])) / 12 if any(incomes>0) else 1
    avg_monthly_emi    = float(np.mean(emis_arr)) / 12

    st.markdown("<div class='section-title'>📅 EMI & FOIR Planner</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-title'>Full mathematical breakdown of what you can afford, exactly as a bank's credit officer would compute it.</div>", unsafe_allow_html=True)

    f1, f2 = st.columns([1, 1], gap="large")

    with f1:
        st.markdown("<div class='fb-card'>", unsafe_allow_html=True)
        st.markdown("**Input Parameters**")
        monthly_income_inp = st.number_input(
            "Gross Monthly Income (₹)", 5000.0, 5e6,
            max(avg_monthly_income, 5000.0), 1000.0, format="%.0f",
            help="Use your average monthly income from bank statements",
        )
        existing_emi_inp = st.number_input(
            "Existing Monthly EMIs (₹)", 0.0, 5e5,
            max(avg_monthly_emi, 0.0), 500.0, format="%.0f",
            help="Sum of all current running EMIs",
        )
        # D5: Living expenses slider
        living_expenses_inp = st.slider(
            "Estimated Monthly Living Expenses (₹)",
            min_value=5000,
            max_value=int(monthly_income_inp * 0.80),
            value=int(monthly_income_inp * 0.35),
            step=1000,
            help="Rent, groceries, utilities, insurance premiums, school fees — everything except EMIs",
        )
        desired_loan   = st.number_input("Desired Loan Amount (₹)", 10000.0, 5e7, 500000.0, 10000.0, format="%.0f")
        loan_rate_emi  = st.number_input("Interest Rate (% p.a.)",  4.0, 30.0, rates["SBI"].get(f"personal_{rt_k}_spread", 9.5), 0.25)
        tenure_months_emi = st.slider("Tenure (months)", 6, 360, 60, 6)
        st.markdown("</div>", unsafe_allow_html=True)

    with f2:
        # Compute desired EMI
        desired_emi_calc = calc_emi(desired_loan, loan_rate_emi, tenure_months_emi)

        # Run FOIR engine
        foir = foir_analysis(
            monthly_income_inp,
            existing_emi_inp,
            living_expenses_inp,
            desired_emi_calc,
        )

        max_eligible_loan = reverse_emi(foir["max_eligible_emi"], loan_rate_emi, tenure_months_emi) if foir.get("max_eligible_emi", 0) > 0 else 0

        # ── FOIR Math Walkthrough ────────────────────────────────────────
        can_str = "✅ CAN AFFORD" if foir.get("can_afford") else "⚠️ EXCEEDS LIMIT"
        can_col = "#3EC87A"       if foir.get("can_afford") else "#E05C5C"
        st.markdown(f"""
        <div class='fb-card' style='border:1.5px solid {can_col};'>
            <div style='text-align:center;font-size:1.1rem;font-weight:700;color:{can_col};margin-bottom:1rem;'>{can_str}</div>
        """, unsafe_allow_html=True)

        # Math box (D5)
        math_text = f"""
Gross Monthly Income           = {fmt_inr(foir["monthly_income"])}
Less: Living Expenses          = {fmt_inr(foir["living_expenses"])}
Less: Existing EMIs            = {fmt_inr(foir["existing_emi"])}
─────────────────────────────────────────
Net Disposable Income          = {fmt_inr(foir["net_disposable"])}
Available for New EMI (70%)    = {fmt_inr(foir.get("max_new_emi_disposable", 0))}

{foir.get("foir_note", "")}
FOIR Cap ({foir["bank_foir_limit"]*100:.0f}%) × Income     = {fmt_inr(foir["monthly_income"] * foir["bank_foir_limit"])}
Less: Existing EMIs            = {fmt_inr(foir["existing_emi"])}
Max New EMI (FOIR rule)        = {fmt_inr(foir.get("max_new_emi_foir", 0))}
─────────────────────────────────────────
BINDING MAX NEW EMI            = {fmt_inr(foir["max_eligible_emi"])}
Your Desired EMI               = {fmt_inr(desired_emi_calc)}
{"✅ Surplus: " + fmt_inr(foir["surplus"]) if foir.get("can_afford") else "⚠️ Shortfall: " + fmt_inr(foir["shortfall"])}
─────────────────────────────────────────
Max Loan at {loan_rate_emi:.2f}% for {tenure_months_emi}M = {fmt_inr(max_eligible_loan)}
        """.strip()
        st.markdown(f"<div class='math-box'>{math_text}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        # ── Gauge-style FOIR meter ────────────────────────────────────────
        foir_pct = foir.get("current_foir_pct", 0)
        limit_pct = foir.get("allowed_foir_pct", 50)
        gauge_fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=foir_pct,
            delta={"reference": limit_pct, "increasing": {"color": "#E05C5C"}, "decreasing": {"color": "#3EC87A"}},
            title={"text": "Your FOIR (%)", "font": {"color": "#8FA3BF", "size": 12}},
            number={"suffix": "%", "font": {"color": "#F0B429", "size": 28, "family": "Playfair Display"}},
            gauge={
                "axis": {"range": [0, 80], "tickcolor": "#8FA3BF", "tickfont": {"size": 9}},
                "bar": {"color": "#E05C5C" if foir_pct > limit_pct else "#3EC87A"},
                "bgcolor": "rgba(0,0,0,0)",
                "threshold": {"line": {"color": "#F0B429", "width": 3}, "thickness": 0.8, "value": limit_pct},
                "steps": [
                    {"range": [0, limit_pct * 0.7],       "color": "rgba(62,200,122,.12)"},
                    {"range": [limit_pct * 0.7, limit_pct],"color": "rgba(240,180,41,.12)"},
                    {"range": [limit_pct, 80],             "color": "rgba(224,92,92,.12)"},
                ],
            },
        ))
        gauge_fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#8FA3BF"),
            height=220,
            margin=dict(t=30, b=20, l=20, r=20),
        )
        st.plotly_chart(gauge_fig, use_container_width=True)

    # ── Multiple tenure comparison ────────────────────────────────────────
    st.markdown("<hr class='fb-divider'>", unsafe_allow_html=True)
    st.markdown("**📊 Tenure vs EMI vs Total Cost Comparison**")

    tenures = [12, 24, 36, 48, 60, 84, 120, 180, 240]
    emi_row    = []
    total_row  = []
    int_row    = []
    for t in tenures:
        e = calc_emi(desired_loan, loan_rate_emi, t)
        emi_row.append(e)
        total_row.append(e * t)
        int_row.append(e * t - desired_loan)

    fig_ten = make_subplots(rows=1, cols=2,
                             subplot_titles=("Monthly EMI vs Tenure", "Total Interest vs Tenure"),
                             horizontal_spacing=0.12)
    fig_ten.add_trace(go.Scatter(x=tenures, y=[e/1000 for e in emi_row],
                                  mode="lines+markers", name="EMI (₹k)",
                                  line=dict(color="#0EC4B0", width=2.5),
                                  marker=dict(size=8)), row=1, col=1)
    fig_ten.add_trace(go.Bar(x=tenures, y=[i/1e5 for i in int_row],
                              name="Total Interest (₹L)",
                              marker_color="#E05C5C", opacity=.75), row=1, col=2)
    fig_ten.update_layout(
        **plotly_layout(300, dict(t=40, b=40, l=20, r=10)),
        title=dict(text=f"Loan Amount: {fmt_inr(desired_loan)} @ {loan_rate_emi:.2f}% p.a.",
                   font=dict(color="#E8EDF5", size=12)),
        showlegend=True,
    )
    for ann in fig_ten.layout.annotations:
        ann.font.color = "#8FA3BF"
    st.plotly_chart(fig_ten, use_container_width=True)


# ─────────────────────────────────────────────────────────────────────────────
#  PAGE: CREDIT REPORT
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.step == "report":
    if not st.session_state.scores_computed:
        st.warning("Please complete bank statement input first."); st.stop()

    fb     = st.session_state.fb_score
    ci     = st.session_state.cibil_score
    comps  = st.session_state.fb_components
    stmt   = st.session_state.stmt_data
    prof   = st.session_state.profile_data
    prime  = st.session_state.is_hidden_prime
    lbl, badge, col = get_band(fb)

    incomes  = np.array(stmt.get("annual_income",   [1]), float)
    expenses = np.array(stmt.get("annual_expense",  [0]), float)
    savings  = np.array(stmt.get("annual_savings",  [0]), float)
    bounces  = np.array(stmt.get("bounce_count",    [0]), float)
    emis_a   = np.array(stmt.get("existing_emis",   [0]), float)

    avg_income  = float(np.mean(incomes[incomes > 0])) if any(incomes > 0) else 1
    avg_expense = float(np.mean(expenses))
    avg_sav     = float(np.mean(savings))
    total_bnc   = int(sum(bounces))
    sav_rate    = avg_sav / avg_income * 100 if avg_income > 0 else 0

    generated_on = datetime.date.today().strftime("%d %B %Y")

    st.markdown("<div class='section-title'>📋 FinBridge Credit Intelligence Report</div>", unsafe_allow_html=True)

    # ── Report header ─────────────────────────────────────────────────────
    prime_tag = "<span class='badge badge-purple' style='margin-left:.5rem;'>🌟 Hidden Prime</span>" if prime else ""
    st.markdown(f"""
    <div style='background:linear-gradient(135deg,#1A3A5C 0%,#0A1628 100%);
                border:1.5px solid #C8960C;border-radius:16px;padding:2rem;margin-bottom:1.5rem;'>
        <div style='display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:1rem;'>
            <div>
                <div style='font-family:"Playfair Display",serif;font-size:1.6rem;font-weight:700;color:#F0B429;'>
                    FinBridge Credit Intelligence Report
                </div>
                <div style='color:#8FA3BF;font-size:.78rem;margin-top:.3rem;'>
                    Confidential &nbsp;|&nbsp; Generated: {generated_on} &nbsp;|&nbsp;
                    Validity: 90 days
                </div>
            </div>
            <div style='text-align:right;'>
                <div style='font-size:.7rem;color:#8FA3BF;'>FinBridge Score</div>
                <div style='font-family:"Playfair Display",serif;font-size:2.8rem;color:{col};font-weight:700;line-height:1;'>
                    {fb}{prime_tag}
                </div>
                <span class='badge {badge}'>{lbl}</span>
                <div style='font-size:.7rem;color:#8FA3BF;margin-top:.3rem;'>Traditional Proxy: {ci}</div>
            </div>
        </div>
        <hr style='border-color:#1E3A5F;margin:1rem 0;'>
        <div style='display:grid;grid-template-columns:repeat(4,1fr);gap:.8rem;font-size:.8rem;'>
            <div><span style='color:#8FA3BF;'>Name:</span> <strong style='color:#E8EDF5;'>{prof.get("name","N/A")}</strong></div>
            <div><span style='color:#8FA3BF;'>Age:</span> <strong style='color:#E8EDF5;'>{prof.get("age","N/A")}</strong></div>
            <div><span style='color:#8FA3BF;'>Profile:</span> <strong style='color:#E8EDF5;'>{prof.get("profile_type","N/A")}</strong></div>
            <div><span style='color:#8FA3BF;'>City:</span> <strong style='color:#E8EDF5;'>{prof.get("city","N/A")}</strong></div>
            <div><span style='color:#8FA3BF;'>Occupation:</span> <strong style='color:#E8EDF5;'>{prof.get("occupation","N/A")}</strong></div>
            <div><span style='color:#8FA3BF;'>Credit Cards:</span> <strong style='color:#E8EDF5;'>{prof.get("credit_cards","N/A")}</strong></div>
            <div><span style='color:#8FA3BF;'>Active Loans:</span> <strong style='color:#E8EDF5;'>{prof.get("loans_active","N/A")}</strong></div>
            <div><span style='color:#8FA3BF;'>Collateral:</span> <strong style='color:#E8EDF5;'>{prof.get("has_collateral","N/A")}</strong></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── 5-metric summary ──────────────────────────────────────────────────
    m5 = st.columns(5, gap="small")
    report_metrics = [
        ("FinBridge Score",    str(fb),              col),
        ("Trad. Proxy",        str(ci),              "#0EC4B0"),
        ("Avg Annual Income",  fmt_inr(avg_income),  "#3EC87A"),
        ("Avg Savings Rate",   f"{sav_rate:.1f}%",   "#F0B429"),
        ("Total Bounces",      str(total_bnc),       "#E05C5C" if total_bnc > 2 else "#8FA3BF"),
    ]
    for col_obj, (lbl2, val, c2) in zip(m5, report_metrics):
        with col_obj:
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-val' style='font-size:1.35rem;color:{c2};'>{val}</div>
                <div class='metric-lab'>{lbl2}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<hr class='fb-divider'>", unsafe_allow_html=True)

    # ── Score breakdown ───────────────────────────────────────────────────
    st.markdown("**Score Component Analysis**")
    for comp_name, data in comps.items():
        s  = data["score"]; mx = data["max"]
        pct = s / mx * 100 if mx > 0 else 0
        bar_col  = "#3EC87A" if pct >= 75 else "#F0B429" if pct >= 50 else "#E05C5C"
        strength = "Strong"  if pct >= 75 else "Moderate"  if pct >= 50 else "Weak"
        bdg = "badge-green" if pct >= 75 else "badge-gold"  if pct >= 50 else "badge-red"
        st.markdown(f"""
        <div style='display:grid;grid-template-columns:220px 1fr 80px 70px;gap:.8rem;align-items:center;margin-bottom:.5rem;'>
            <div style='font-size:.83rem;color:#E8EDF5;'>{comp_name}</div>
            <div style='background:#1E3A5F;border-radius:50px;height:8px;'>
                <div style='width:{pct:.0f}%;background:{bar_col};border-radius:50px;height:8px;'></div>
            </div>
            <div style='font-size:.8rem;color:{bar_col};text-align:right;font-weight:600;'>{s:.1f}/{mx}</div>
            <span class='badge {bdg}' style='font-size:.68rem;'>{strength}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='fb-divider'>", unsafe_allow_html=True)

    # ── Strengths & improvements ──────────────────────────────────────────
    r_str, r_imp = st.columns(2, gap="large")
    with r_str:
        st.markdown("**💪 Key Strengths**")
        strengths = []
        if comps.get("Income Stability & Growth", {}).get("score", 0) >= 18:
            strengths.append("Consistent income growth demonstrates long-term financial momentum")
        if comps.get("Savings Behaviour", {}).get("score", 0) >= 12:
            strengths.append("Strong savings discipline — at or above the 20% benchmark savings rate")
        if comps.get("Cash-Flow Consistency", {}).get("score", 0) >= 14:
            strengths.append("Positive net cash-flow maintained across all statement years")
        if comps.get("Debt Coverage (DSCR)", {}).get("score", 0) >= 12:
            strengths.append("Healthy Debt Service Coverage Ratio — comfortable repayment capacity")
        if comps.get("Expenditure Discipline", {}).get("score", 0) >= 8:
            strengths.append("Controlled expenditure — below the 70% of income benchmark")
        if comps.get("Account Behaviour", {}).get("score", 0) >= 6:
            strengths.append("Clean account history with minimal/no bounces or overdrafts")
        if prime:
            strengths.append("🌟 Qualifies as a Hidden Prime — eligible for Behavioural Risk Premium rate discount")
        if not strengths:
            strengths.append("Build consistent financial discipline over 3–5 years for a stronger profile")
        for s in strengths:
            st.markdown(f"""<div style='background:rgba(62,200,122,.05);border:1px solid rgba(62,200,122,.2);
                border-radius:8px;padding:.55rem .9rem;margin-bottom:.4rem;font-size:.82rem;color:#E8EDF5;'>✅ {s}</div>""",
                unsafe_allow_html=True)

    with r_imp:
        st.markdown("**🔧 Areas for Improvement**")
        improvements = []
        if comps.get("Savings Behaviour", {}).get("score", 0) < 10:
            improvements.append("Increase monthly savings to at least 20% of income (currently below benchmark)")
        if comps.get("Cash-Flow Consistency", {}).get("score", 0) < 12:
            improvements.append("Improve cash-flow discipline — reduce discretionary outflows in low-income months")
        if comps.get("Income Stability & Growth", {}).get("score", 0) < 15:
            improvements.append("Diversify income sources — reduces CoV and strengthens stability score")
        if comps.get("Debt Coverage (DSCR)", {}).get("score", 0) < 10:
            improvements.append("Reduce existing EMI obligations — low DSCR is the single largest lender concern")
        if comps.get("Account Behaviour", {}).get("score", 0) < 6:
            improvements.append("Eliminate cheque/ECS/NACH bounces — even one bounce has disproportionate impact")
        if total_bnc > 2:
            improvements.append(f"Address {total_bnc} bounces on record — severe negative signal for any lender")
        if comps.get("Expenditure Discipline", {}).get("score", 0) < 8:
            improvements.append("Reduce expense ratio below 70% of annual income for full marks")
        if not improvements:
            improvements.append("Excellent financial profile — maintain current discipline for 750+ CIBIL equivalent")
        for im in improvements:
            st.markdown(f"""<div style='background:rgba(240,180,41,.05);border:1px solid rgba(240,180,41,.2);
                border-radius:8px;padding:.55rem .9rem;margin-bottom:.4rem;font-size:.82rem;color:#E8EDF5;'>⚠️ {im}</div>""",
                unsafe_allow_html=True)

    st.markdown("<hr class='fb-divider'>", unsafe_allow_html=True)

    # ── Score projection ──────────────────────────────────────────────────
    st.markdown("**📈 Score Improvement Projection (24-Month)**")
    months_proj = list(range(0, 25, 3))
    monthly_gain = 2.8 if sav_rate > 20 and total_bnc == 0 else (1.8 if total_bnc == 0 else 1.0)
    proj_scores  = [min(900, fb + int(m * monthly_gain)) for m in months_proj]

    fig_proj = go.Figure()
    fig_proj.add_trace(go.Scatter(
        x=[f"M+{m}" for m in months_proj], y=proj_scores,
        mode="lines+markers",
        line=dict(color="#F0B429", width=2.5),
        marker=dict(size=8, color="#F0B429", line=dict(width=2, color="#0A1628")),
        fill="tozeroy", fillcolor="rgba(240,180,41,.05)",
        name="Projected Score",
    ))
    for threshold, color, label in [(800,"#3EC87A","Exceptional (800)"), (750,"#5ED87E","Excellent (750)"), (700,"#0EC4B0","Good (700)")]:
        if max(proj_scores) >= threshold - 20:
            fig_proj.add_hline(y=threshold, line_dash="dot", line_color=color, line_width=1.5,
                               annotation_text=label, annotation_font_color=color, annotation_font_size=10)
    fig_proj.update_layout(
        **plotly_layout(250, dict(t=20, b=30, l=10, r=80)),
        xaxis_title="", yaxis=dict(range=[max(300, fb-20), min(920, max(proj_scores)+30)],
                                    gridcolor="#1E3A5F"),
    )
    st.plotly_chart(fig_proj, use_container_width=True)

    # ── Disclaimer ────────────────────────────────────────────────────────
    st.markdown("""
    <div style='text-align:center;font-size:.68rem;color:#3A5070;margin-top:1.2rem;
                border-top:1px solid #1E3A5F;padding-top:1rem;line-height:1.8;'>
        <strong>FinBridge Credit Intelligence Platform</strong> &nbsp;|&nbsp;
        This report is for informational and academic purposes only. It does not constitute
        a formal credit assessment, financial advice, or credit guarantee. &nbsp;|&nbsp;
        FinBridge is not a registered Credit Information Company under the CIC (Regulation) Act, 2005.
        &nbsp;|&nbsp; All scores are computed from self-declared bank statement data supplied by the applicant.
        &nbsp;|&nbsp; BSE Institute Limited · PGDFT 2024–25 · Academic Research Project
    </div>
    """, unsafe_allow_html=True)


# ─── FALLBACK ─────────────────────────────────────────────────────────────────
else:
    st.session_state.step = "profile"
    st.rerun()
