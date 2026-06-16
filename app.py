"""
Band Support System - Multi-Agent AI Collaboration Platform
Polished for Hackathon Submission
"""
import os
import time
import yaml
import streamlit as st
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# --- Page config ---
st.set_page_config(
    page_title="Band Support System | AI Agent Orchestrator",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CSS (Enhanced for Hackathon) ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');
* { font-family: 'Inter', sans-serif; }

.stApp {
    background: #05070A;
    color: #e0e0ff;
}
#MainMenu, footer, header { visibility: hidden; }

/* Background pattern */
[data-testid="stAppViewContainer"] {
    background-image: radial-gradient(rgba(123, 47, 190, 0.05) 1px, transparent 1px);
    background-size: 30px 30px;
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background: rgba(5, 7, 10, 0.98);
    border-right: 1px solid rgba(123, 47, 190, 0.15);
    backdrop-filter: blur(20px);
}

/* Glassmorphism Containers */
.glass-card {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    padding: 28px;
    margin-bottom: 24px;
    backdrop-filter: blur(12px);
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}
.glass-card:hover {
    border: 1px solid rgba(123, 47, 190, 0.3);
    box-shadow: 0 12px 40px rgba(123, 47, 190, 0.1);
    transform: translateY(-2px);
}

/* Sticky Status Bar */
.sticky-status {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    background: linear-gradient(90deg, #7B2FBE 0%, #FF6B35 100%);
    color: white;
    text-align: center;
    padding: 14px;
    z-index: 9999;
    font-weight: 700;
    backdrop-filter: blur(15px);
    border-bottom: 1px solid rgba(255, 255, 255, 0.2);
    font-size: 0.95rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    box-shadow: 0 4px 25px rgba(0,0,0,0.5);
}

/* Typing Indicator */
@keyframes blink {
    0% { opacity: .2; }
    20% { opacity: 1; }
    100% { opacity: .2; }
}
.typing {
    font-size: 1.5rem;
    font-weight: bold;
    color: #a78bfa;
    display: flex;
    gap: 6px;
    padding: 12px 0;
    justify-content: center;
}
.typing span {
    animation-name: blink;
    animation-duration: 1.4s;
    animation-iteration-count: infinite;
    animation-fill-mode: both;
}
.typing span:nth-child(2) { animation-delay: .2s; }
.typing span:nth-child(3) { animation-delay: .4s; }

/* Transition Notification */
.transition-msg {
    text-align: center;
    color: rgba(167, 139, 250, 0.5);
    font-size: 0.75rem;
    font-weight: 700;
    margin: 20px 0;
    letter-spacing: 0.2em;
    text-transform: uppercase;
}

/* Summary Card (Polished) */
.summary-card {
    background: linear-gradient(135deg, rgba(123, 47, 190, 0.1) 0%, rgba(255, 107, 53, 0.1) 100%);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 16px;
    padding: 24px;
    margin-top: 30px;
    display: flex;
    justify-content: space-around;
    align-items: center;
    text-align: center;
    backdrop-filter: blur(10px);
}
.summary-item { flex: 1; }
.summary-val {
    font-weight: 800;
    font-size: 1.25rem;
    color: #ffffff;
    font-family: 'JetBrains Mono', monospace;
}
.summary-lbl {
    font-size: 0.7rem;
    color: rgba(200, 200, 255, 0.5);
    text-transform: uppercase;
    margin-top: 6px;
    letter-spacing: 0.05em;
}

/* Header styling */
.header-container {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    padding-bottom: 24px;
    margin-bottom: 32px;
}
.header-title {
    font-size: 2rem;
    font-weight: 900;
    letter-spacing: 0.08em;
    background: linear-gradient(90deg, #ffffff 0%, #a78bfa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.header-subtitle {
    font-size: 0.9rem;
    color: rgba(200, 200, 255, 0.4);
    margin-top: 6px;
    font-weight: 500;
}

/* Agent Network Sidebar Cards */
.sidebar-agent-card {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 14px;
}
.sidebar-agent-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #2ecc71;
    box-shadow: 0 0 12px #2ecc71;
    animation: statusPulse 2s infinite;
}

/* Chat bubble styling */
.chat-bubble {
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 20px;
    line-height: 1.6;
    font-size: 0.95rem;
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #e0e0ff;
}
.bubble-user { background: rgba(59, 130, 246, 0.05); border-color: rgba(59, 130, 246, 0.15); }
.bubble-triage { background: rgba(255, 107, 53, 0.05); border-color: rgba(255, 107, 53, 0.15); }
.bubble-support { background: rgba(123, 47, 190, 0.05); border-color: rgba(123, 47, 190, 0.15); }
.bubble-manager-approved { background: rgba(46, 204, 113, 0.05); border-color: rgba(46, 204, 113, 0.15); }
.bubble-manager-rejected { background: rgba(239, 68, 68, 0.05); border-color: rgba(239, 68, 68, 0.15); }

.bubble-sender {
    font-size: 0.8rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* Metrics grid */
.metric-tile {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 14px;
    padding: 18px;
    text-align: center;
}
.metric-tile-val { font-size: 1.5rem; font-weight: 800; font-family: 'JetBrains Mono', monospace; }

/* Streamlit custom modifications */
.stTextArea textarea {
    background: rgba(255, 255, 255, 0.03) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    color: #ffffff !important;
    border-radius: 16px !important;
    font-size: 1rem !important;
}
.stTextArea textarea:focus {
    border-color: rgba(123, 47, 190, 0.5) !important;
    box-shadow: 0 0 0 2px rgba(123, 47, 190, 0.2) !important;
}

/* Hackathon Badge */
.hackathon-badge {
    background: rgba(167, 139, 250, 0.1);
    color: #a78bfa;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    border: 1px solid rgba(167, 139, 250, 0.3);
}
</style>
""", unsafe_allow_html=True)


# --- Helper Database & API calls ---
@st.cache_data
def load_config():
    p = Path("agent_config.yaml")
    return yaml.safe_load(p.read_text()) if p.exists() else {}


@st.cache_data
def load_faq():
    try:
        import openpyxl
        wb = openpyxl.load_workbook(Path("data/faq_knowledge_base.xlsx"), data_only=True)
        ws = wb["FAQ"]
        db = {}
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not row[0]:
                continue
            _, cat, _, q, sol, _ = row
            cat = str(cat).lower().strip()
            db.setdefault(cat, []).append(f"Q: {q}\nA: {sol}")
        return db
    except Exception:
        return {}


def categorize(text: str) -> dict:
    t = text.lower()
    if any(w in t for w in ["refund","money back","return","charge"]):
        return {"category":"refund","priority":"high"}
    if any(w in t for w in ["delivery","shipping","late","not arrived","track"]):
        return {"category":"delivery","priority":"medium"}
    if any(w in t for w in ["broken","defect","damaged","not working","faulty"]):
        return {"category":"product_defect","priority":"high"}
    if any(w in t for w in ["login","account","password","access"]):
        return {"category":"account_issue","priority":"medium"}
    return {"category":"other","priority":"low"}


def faq_lookup(category: str, db: dict) -> str:
    entries = db.get(category, db.get("other", []))
    return "\n\n".join(entries[:3]) if entries else "No specific FAQ found. Please escalate to a human agent."


def evaluate(category: str, priority: str, solution: str, confidence: str) -> dict:
    score = 100
    issues = []
    if priority == "high" and confidence == "Low":
        score -= 30
        issues.append("High priority but low confidence")
    if len(solution) < 50:
        score -= 20
        issues.append("Solution too brief")
    if category in ["refund","product_defect"] and not any(w in solution.lower() for w in ["refund","replace","return"]):
        score -= 25
        issues.append("Missing refund/replacement option")
    
    decision = "APPROVED" if score >= 70 else ("APPROVED_WITH_NOTE" if score >= 40 else "REJECTED")
    return {"decision": decision, "score": score, "issues": issues}


def llm_featherless(system: str, user: str, max_tokens: int = 280) -> str:
    key = os.getenv("FEATHERLESS_API_KEY","")
    if not key:
        return "No FEATHERLESS_API_KEY environment variable detected."
    try:
        c = OpenAI(base_url="https://api.featherless.ai/v1", api_key=key)
        r = c.chat.completions.create(
            model="Qwen/Qwen2.5-72B-Instruct",
            messages=[{"role":"system","content":system},{"role":"user","content":user}],
            max_tokens=max_tokens, temperature=0.4,
        )
        return r.choices[0].message.content.strip()
    except Exception as e:
        return f"Featherless error: {e}"


def llm_aiml(system: str, user: str, max_tokens: int = 220) -> str:
    key = os.getenv("AIML_API_KEY","")
    if not key:
        return "No AIML_API_KEY environment variable detected."
    try:
        c = OpenAI(base_url="https://api.aimlapi.com/v1", api_key=key)
        r = c.chat.completions.create(
            model="gpt-4o",
            messages=[{"role":"system","content":system},{"role":"user","content":user}],
            max_tokens=max_tokens, temperature=0.35,
        )
        return r.choices[0].message.content.strip()
    except Exception as e:
        return f"AI/ML error: {e}"


# --- Session state initialization ---
for k, v in [
    ("history", []),
    ("counter", 1001),
    ("selected_history_id", None),
    ("triage_processed_count", 0),
    ("support_processed_count", 0),
    ("manager_processed_count", 0),
    ("run_animation_data", None)
]:
    st.session_state.setdefault(k, v)


# --- HTML component rendering for Pipeline Animation (Fixed Visibility) ---
def render_pipeline_animation(category, priority, solution, decision, run_id):
    clean_sol = solution.replace("\n", " ").replace("'", "\\'").replace('"', '\\"')
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    body {
      background: #05070A;
      color: #e0e0ff;
      font-family: 'Inter', sans-serif;
      margin: 0;
      padding: 0;
      overflow: visible;
    }
    .pipeline-container {
      background-color: transparent;
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 20px;
      padding: 60px 40px;
      position: relative;
      display: flex;
      justify-content: space-between;
      align-items: center;
      box-sizing: border-box;
      height: 240px;
    }
    /* Removed the moving top bar as requested */
    
    .node-container {
      position: relative;
      display: flex;
      flex-direction: column;
      align-items: center;
      width: 140px;
      text-align: center;
      z-index: 10;
    }
    .node-circle {
      width: 60px;
      height: 60px;
      border-radius: 50%;
      border: 2px solid rgba(255, 255, 255, 0.15);
      background: #05070A;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 800;
      font-size: 1.4rem;
      transition: all 0.6s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    .triage-color { color: #FF6B35; border-color: rgba(255, 107, 53, 0.3); }
    .support-color { color: #7B2FBE; border-color: rgba(123, 47, 190, 0.3); }
    .manager-color { color: #2ECC71; border-color: rgba(46, 204, 113, 0.3); }
    
    .node-label {
      margin-top: 12px;
      font-weight: 700;
      font-size: 0.85rem;
      color: #ffffff;
      letter-spacing: 0.05em;
    }
    .node-status {
      margin-top: 6px;
      font-size: 0.7rem;
      color: rgba(167, 139, 250, 0.6);
      font-weight: 600;
      text-transform: uppercase;
    }
    .info-bubble {
      position: absolute;
      bottom: 110%;
      left: 50%;
      transform: translateX(-50%) scale(0.8);
      width: 180px;
      background: rgba(15, 20, 30, 0.95);
      border: 1px solid rgba(255, 255, 255, 0.12);
      border-radius: 12px;
      padding: 10px 14px;
      font-size: 0.75rem;
      color: #ffffff; /* Fixed: White text for visibility */
      opacity: 0;
      pointer-events: none;
      transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
      box-shadow: 0 12px 40px rgba(0, 0, 0, 0.8);
      backdrop-filter: blur(10px);
      z-index: 100;
      line-height: 1.5;
    }
    .info-bubble.show {
      transform: translateX(-50%) scale(1);
      opacity: 1;
    }
    .line-container {
      position: relative;
      flex: 1;
      height: 3px; /* Slightly thicker */
      margin: 0 -15px;
      align-self: center;
      top: -26px;
    }
    .line-base {
      position: absolute;
      top: 0; left: 0; width: 100%; height: 100%;
      background: rgba(255, 255, 255, 0.1);
    }
    .line-active {
      position: absolute;
      top: 0; left: 0; height: 100%; width: 0%;
      transition: width 2s linear;
    }
    /* Fixed: Brighter colors for visibility on black background */
    .line-active-triage {
      background: #FF6B35;
      box-shadow: 0 0 15px #FF6B35;
    }
    .line-active-support {
      background: #9d50bb; /* Brighter purple */
      box-shadow: 0 0 15px #9d50bb;
    }
    .packet {
      position: absolute;
      top: -5px; left: 0;
      width: 12px; height: 12px;
      border-radius: 50%;
      opacity: 0;
      z-index: 5;
    }
    .packet-triage {
      background: #FF6B35;
      box-shadow: 0 0 12px #FF6B35;
    }
    .packet-support {
      background: #9d50bb;
      box-shadow: 0 0 12px #9d50bb;
    }
    
    @keyframes flow-packet {
      0% { left: 0%; opacity: 0; }
      10% { opacity: 1; }
      90% { opacity: 1; }
      100% { left: 100%; opacity: 0; }
    }
    .packet.animating {
      animation: flow-packet 2s linear infinite;
    }
    
    .node-circle.active-triage {
      box-shadow: 0 0 30px #FF6B35;
      border-color: #FF6B35;
      background: rgba(255, 107, 53, 0.15);
      animation: pulse-triage 1.5s infinite;
    }
    .node-circle.active-support {
      box-shadow: 0 0 30px #7B2FBE;
      border-color: #7B2FBE;
      background: rgba(123, 47, 190, 0.15);
      animation: pulse-support 1.5s infinite;
    }
    .node-circle.active-manager-eval {
      box-shadow: 0 0 30px #2ECC71;
      border-color: #2ECC71;
      background: rgba(46, 204, 113, 0.15);
      animation: pulse-manager-eval 1.5s infinite;
    }
    .node-circle.done-triage { border-color: #FF6B35; box-shadow: 0 0 15px rgba(255, 107, 53, 0.5); }
    .node-circle.done-support { border-color: #7B2FBE; box-shadow: 0 0 15px rgba(123, 47, 190, 0.5); }
    .node-circle.done-manager-approved {
      border-color: #2ECC71;
      box-shadow: 0 0 30px #2ECC71;
      background: rgba(46, 204, 113, 0.2);
    }
    .node-circle.done-manager-rejected {
      border-color: #ef4444;
      box-shadow: 0 0 30px #ef4444;
      background: rgba(239, 68, 68, 0.2);
    }
    
    @keyframes pulse-triage {
      0% { box-shadow: 0 0 0 0 rgba(255, 107, 53, 0.8); }
      70% { box-shadow: 0 0 0 20px rgba(255, 107, 53, 0); }
      100% { box-shadow: 0 0 0 0 rgba(255, 107, 53, 0); }
    }
    @keyframes pulse-support {
      0% { box-shadow: 0 0 0 0 rgba(123, 47, 190, 0.8); }
      70% { box-shadow: 0 0 0 20px rgba(123, 47, 190, 0); }
      100% { box-shadow: 0 0 0 0 rgba(123, 47, 190, 0); }
    }
    @keyframes pulse-manager-eval {
      0% { box-shadow: 0 0 0 0 rgba(46, 204, 113, 0.8); }
      70% { box-shadow: 0 0 0 20px rgba(46, 204, 113, 0); }
      100% { box-shadow: 0 0 0 0 rgba(46, 204, 113, 0); }
    }
    </style>
    </head>
    <body>
    <div class="pipeline-container">
      <div class="node-container" id="node-triage">
        <div class="node-circle triage-color" title="Triage Agent">T</div>
        <div class="node-label">Triage Agent</div>
        <div class="node-status" id="status-triage">Idle</div>
        <div class="info-bubble" id="bubble-triage"></div>
      </div>
      
      <div class="line-container">
        <div class="line-base"></div>
        <div class="line-active line-active-triage" id="line-1"></div>
        <div class="packet packet-triage" id="packet-1"></div>
      </div>
      
      <div class="node-container" id="node-support">
        <div class="node-circle support-color" title="Support Agent">S</div>
        <div class="node-label">Support Agent</div>
        <div class="node-status" id="status-support">Idle</div>
        <div class="info-bubble" id="bubble-support"></div>
      </div>
      
      <div class="line-container">
        <div class="line-base"></div>
        <div class="line-active line-active-support" id="line-2"></div>
        <div class="packet packet-support" id="packet-2"></div>
      </div>
      
      <div class="node-container" id="node-manager">
        <div class="node-circle manager-color" title="Manager Agent">M</div>
        <div class="node-label">Manager Agent</div>
        <div class="node-status" id="status-manager">Idle</div>
        <div class="info-bubble" id="bubble-manager"></div>
      </div>
    </div>
    
    <script>
    function runTimeline(category, priority, solution, decision) {
      const reset = () => {
        document.querySelectorAll('.node-circle').forEach(c => {
          c.className = c.classList.contains('triage-color') ? 'node-circle triage-color' : 
                        c.classList.contains('support-color') ? 'node-circle support-color' : 'node-circle manager-color';
        });
        document.querySelectorAll('.info-bubble').forEach(b => {
          b.classList.remove('show');
          b.innerHTML = '';
        });
        document.querySelectorAll('.node-status').forEach(s => {
          s.innerText = 'Idle';
        });
        document.getElementById('line-1').style.width = '0%';
        document.getElementById('line-2').style.width = '0%';
        document.getElementById('packet-1').classList.remove('animating');
        document.getElementById('packet-2').classList.remove('animating');
      };
      reset();
      
      // Step 1 (0-2s): Triage Agent active
      setTimeout(() => {
        const c = document.querySelector('#node-triage .node-circle');
        c.classList.add('active-triage');
        document.getElementById('status-triage').innerText = 'Analyzing...';
      }, 100);
    
      // Step 2 (2-4s): Triage Agent done
      setTimeout(() => {
        const c = document.querySelector('#node-triage .node-circle');
        c.classList.remove('active-triage');
        c.classList.add('done-triage');
        document.getElementById('status-triage').innerText = 'Done';
        
        const bubble = document.getElementById('bubble-triage');
        bubble.innerHTML = '<strong style="color:#FF6B35">CATEGORY:</strong> ' + category.toUpperCase() + '<br><strong style="color:#FF6B35">PRIORITY:</strong> ' + priority.toUpperCase();
        bubble.classList.add('show');
        
        document.getElementById('line-1').style.width = '100%';
        document.getElementById('packet-1').classList.add('animating');
      }, 2000);
    
      // Step 3 (4-6s): Support Agent active
      setTimeout(() => {
        document.getElementById('packet-1').classList.remove('animating');
        const c = document.querySelector('#node-support .node-circle');
        c.classList.add('active-support');
        document.getElementById('status-support').innerText = 'Searching FAQ...';
      }, 4000);
    
      // Step 4 (6-8s): Support Agent done
      setTimeout(() => {
        const c = document.querySelector('#node-support .node-circle');
        c.classList.remove('active-support');
        c.classList.add('done-support');
        document.getElementById('status-support').innerText = 'Done';
        
        const bubble = document.getElementById('bubble-support');
        bubble.innerHTML = '<strong style="color:#a78bfa">DRAFTED SOLUTION:</strong><br>' + (solution.length > 55 ? solution.substring(0, 55) + '...' : solution);
        bubble.classList.add('show');
        
        document.getElementById('line-2').style.width = '100%';
        document.getElementById('packet-2').classList.add('animating');
      }, 6000);
    
      // Step 5 (8-10s): Manager Agent active
      setTimeout(() => {
        document.getElementById('packet-2').classList.remove('animating');
        const c = document.querySelector('#node-manager .node-circle');
        c.classList.add('active-manager-eval');
        document.getElementById('status-manager').innerText = 'Evaluating...';
      }, 8000);
    
      // Step 6 (10-12s): Manager Agent decision
      setTimeout(() => {
        const c = document.querySelector('#node-manager .node-circle');
        c.classList.remove('active-manager-eval');
        
        const isApproved = decision.includes('APPROVED');
        const bubble = document.getElementById('bubble-manager');
        bubble.innerHTML = '<strong style="color:#2ECC71">DECISION:</strong><br>' + decision.replace('_', ' ');
        bubble.classList.add('show');
        
        if (isApproved) {
          c.classList.add('done-manager-approved');
          document.getElementById('status-manager').innerText = 'Approved';
        } else {
          c.classList.add('done-manager-rejected');
          document.getElementById('status-manager').innerText = 'Rejected';
        }
      }, 10000);
    }
    
    runTimeline('{category}', '{priority}', '{clean_sol}', '{decision}');
    </script>
    </body>
    </html>
    """.replace('{category}', category).replace('{priority}', priority).replace('{clean_sol}', clean_sol).replace('{decision}', decision)
    st.components.v1.html(html_content, height=260)


# --- Left Sidebar ---
with st.sidebar:
    st.markdown("""
    <div style="padding: 10px 0;">
        <div style="display: flex; align-items: center; gap: 8px;">
            <div style="font-weight: 800; font-size: 1.2rem; color: #ffffff; letter-spacing: 0.05em; text-transform: uppercase;">Agent Network</div>
            <div class="hackathon-badge">Hackathon Edition</div>
        </div>
        <div style="font-size: 0.72rem; color: rgba(200, 200, 255, 0.45); margin-top: 4px;">Real-time Orchestration Layer</div>
    </div>
    <hr style="margin: 10px 0 20px 0; border: none; border-top: 1px solid rgba(255,255,255,0.08);">
    """, unsafe_allow_html=True)

    agents_info = [
        ("Triage Agent", "Qwen2.5-72B", "#FF6B35", "triage_processed_count"),
        ("Support Agent", "Qwen2.5-72B", "#7B2FBE", "support_processed_count"),
        ("Manager Agent", "GPT-4o", "#2ECC71", "manager_processed_count")
    ]
    for name, model_details, color_hex, count_key in agents_info:
        st.markdown(f"""
        <div class="sidebar-agent-card">
            <div class="sidebar-agent-dot"></div>
            <div class="sidebar-agent-details">
                <div class="sidebar-agent-name" style="color: {color_hex}">{name}</div>
                <div class="sidebar-agent-meta">{model_details}</div>
            </div>
            <div class="sidebar-agent-count">{st.session_state[count_key]}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <hr style="margin: 25px 0 15px 0; border: none; border-top: 1px solid rgba(255,255,255,0.08);">
    <div style="font-weight: 700; font-size: 0.85rem; color: #ffffff; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 12px;">Audit Trail</div>
    """, unsafe_allow_html=True)

    if st.session_state.history:
        st.markdown('<div class="history-scroll-list">', unsafe_allow_html=True)
        for item in reversed(st.session_state.history):
            prio_class = f"badge-prio-{item['priority']}"
            dec_class = "badge-dec-approved" if "APPROVED" in item['decision'] else "badge-dec-rejected"
            
            label = f"#{item['id']} | {item['category'].upper()}"
            if st.button(label, key=f"btn_hist_{item['id']}", use_container_width=True):
                st.session_state.selected_history_id = item['id']
                st.session_state.run_animation_data = None
                st.rerun()
                
            st.markdown(f"""
            <div style="font-size: 0.68rem; color: rgba(200, 200, 255, 0.4); margin-top: -6px; margin-bottom: 12px; padding-left: 10px; display: flex; justify-content: space-between;">
                <span class="{prio_class}">{item['priority'].upper()}</span>
                <span class="{dec_class}">{item['decision'].replace('_', ' ')}</span>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="font-size: 0.75rem; color: rgba(200, 200, 255, 0.3); padding: 10px 0;">Waiting for data...</div>', unsafe_allow_html=True)

    if st.session_state.selected_history_id is not None:
        if st.button("New Live Session", use_container_width=True):
            st.session_state.selected_history_id = None
            st.session_state.run_animation_data = None
            st.rerun()

    if st.session_state.history:
        if st.button("Wipe History", use_container_width=True, key="clear_history_btn"):
            st.session_state.history = []
            st.session_state.selected_history_id = None
            st.session_state.run_animation_data = None
            st.session_state.triage_processed_count = 0
            st.session_state.support_processed_count = 0
            st.session_state.manager_processed_count = 0
            st.rerun()


# --- Main Dashboard Header ---
st.markdown("""
<div class="header-container">
    <div>
        <div class="header-title">BAND SUPPORT SYSTEM</div>
        <div class="header-subtitle">Agentic Multi-Layer Decision Pipeline</div>
    </div>
    <div class="system-status-container">
        <div class="status-indicator-dot"></div>
        <div style="font-size: 0.8rem; font-weight: 700; color: #ffffff; margin-right: 15px; text-transform: uppercase; letter-spacing: 0.05em;">Orchestrator Online</div>
        <div class="live-badge">
            <div class="live-dot"></div>
            <div>Live</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# --- Complaint Submission Input ---
if st.session_state.selected_history_id is None:
    st.markdown("### <span style='color:#a78bfa;'>01</span> | Customer Input", unsafe_allow_html=True)
    
    with st.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        
        example_complaints = [
            "Select a pre-configured scenario...",
            "My laptop (Order #12345) is 2 weeks late. Tracking says it's stuck in New Jersey.",
            "I was charged $150 twice for my subscription. I need a refund for the duplicate charge.",
            "The headphones arrived with the left earbud completely dead. It's a hardware defect.",
            "My order arrived completely broken — I want a replacement.",
            "Password reset emails aren't reaching my inbox. I'm locked out of my account.",
        ]
        chosen = st.selectbox("Quick Examples", example_complaints, label_visibility="collapsed")
        default_val = "" if chosen == example_complaints[0] else chosen
        
        complaint_text = st.text_area(
            "Describe the customer issue...",
            value=default_val,
            height=140,
            placeholder="Enter customer complaint here...",
            label_visibility="collapsed"
        )
        
        run = st.button("Submit Complaint", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    if run and complaint_text.strip():
        start_time = time.time()
        
        # Placeholders
        status_bar = st.empty()
        st.markdown("### <span style='color:#a78bfa;'>02</span> | Pipeline Execution", unsafe_allow_html=True)
        triage_placeholder = st.empty()
        transition_1 = st.empty()
        support_placeholder = st.empty()
        transition_2 = st.empty()
        manager_placeholder = st.empty()
        summary_placeholder = st.empty() # Summary will be filled LAST
        
        # --- Step 1: Triage ---
        status_bar.markdown('<div class="sticky-status">Triage Agent: Analyzing Intent & Priority...</div>', unsafe_allow_html=True)
        triage_placeholder.markdown('<div class="typing"><span>.</span><span>.</span><span>.</span></div>', unsafe_allow_html=True)
        
        cat_result = categorize(complaint_text)
        category = cat_result["category"]
        priority = cat_result["priority"]
        
        triage_text = llm_featherless(
            system="You are Triage Agent. Write a concise professional triage summary in 2-3 sentences.",
            user=f"Complaint: {complaint_text}\nCategory: {category}\nPriority: {priority}",
            max_tokens=180,
        )
        st.session_state.triage_processed_count += 1
        
        triage_placeholder.markdown(f"""
        <div class="chat-bubble bubble-triage">
            <div class="bubble-sender sender-triage">🛡️ Triage Agent</div>
            <div>{triage_text}</div>
        </div>
        """, unsafe_allow_html=True)
        
        time.sleep(1.5)
        
        # --- Step 2: Support ---
        transition_1.markdown('<div class="transition-msg">Routing to Support Engine...</div>', unsafe_allow_html=True)
        status_bar.markdown('<div class="sticky-status">Support Agent: Searching FAQ Knowledge Base...</div>', unsafe_allow_html=True)
        support_placeholder.markdown('<div class="typing"><span>.</span><span>.</span><span>.</span></div>', unsafe_allow_html=True)
        
        faq_db = load_faq()
        faq_content = faq_lookup(category, faq_db)
        entry_count = len(faq_db.get(category, []))
        confidence = "High" if entry_count >= 2 else ("Medium" if entry_count == 1 else "Low")
        
        support_text = llm_featherless(
            system="You are Support Agent for an ecommerce support team. Write a helpful, empathetic solution under 160 words.",
            user=f"Complaint: {complaint_text}\nCategory: {category} | Priority: {priority}\n\nFAQ Knowledge Base:\n{faq_content}",
            max_tokens=300,
        )
        st.session_state.support_processed_count += 1
        
        support_placeholder.markdown(f"""
        <div class="chat-bubble bubble-support">
            <div class="bubble-sender sender-support">🛠️ Support Agent</div>
            <div>{support_text}</div>
        </div>
        """, unsafe_allow_html=True)
        
        time.sleep(1.5)
        
        # --- Step 3: Manager ---
        transition_2.markdown('<div class="transition-msg">Escalating for Final Approval...</div>', unsafe_allow_html=True)
        status_bar.markdown('<div class="sticky-status">Manager Agent: Evaluating Quality & Decision...</div>', unsafe_allow_html=True)
        manager_placeholder.markdown('<div class="typing"><span>.</span><span>.</span><span>.</span></div>', unsafe_allow_html=True)
        
        eval_result = evaluate(category, priority, support_text, confidence)
        decision = eval_result["decision"]
        score = eval_result["score"]
        issues = eval_result["issues"]
        
        issue_str = ", ".join(issues) if issues else "None"
        manager_text = llm_aiml(
            system="You are Manager Agent. Write a brief, professional 2-sentence management decision.",
            user=f"Complaint: {complaint_text}\nSolution: {support_text}\nScore: {score}/100\nDecision: {decision}\nIssues: {issue_str}",
            max_tokens=200,
        )
        st.session_state.manager_processed_count += 1
        
        m_bubble_cls = "bubble-manager-approved" if "APPROVED" in decision else "bubble-manager-rejected"
        m_sender_cls = "sender-manager-approved" if "APPROVED" in decision else "sender-manager-rejected"
        manager_placeholder.markdown(f"""
        <div class="chat-bubble {m_bubble_cls}">
            <div class="bubble-sender {m_sender_cls}">⚖️ Manager Agent</div>
            <div>{manager_text}</div>
        </div>
        """, unsafe_allow_html=True)
        
        # --- Step 4: Summary (Now at the bottom) ---
        status_bar.empty()
        time_taken = round(time.time() - start_time, 1)
        record_id = st.session_state.counter
        
        summary_placeholder.markdown(f"""
        <div class="summary-card">
            <div class="summary-item">
                <div class="summary-val">#{record_id}</div>
                <div class="summary-lbl">Record ID</div>
            </div>
            <div class="summary-item">
                <div class="summary-val">{category.upper()}</div>
                <div class="summary-lbl">Category</div>
            </div>
            <div class="summary-item">
                <div class="summary-val" style="color: {'#2ecc71' if 'APPROVED' in decision else '#ef4444'}">{decision.replace('_', ' ')}</div>
                <div class="summary-lbl">Final Decision</div>
            </div>
            <div class="summary-item">
                <div class="summary-val">{time_taken}s</div>
                <div class="summary-lbl">Processing Time</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Save record
        st.session_state.counter += 1
        new_record = {
            "id": record_id,
            "complaint": complaint_text,
            "category": category,
            "priority": priority,
            "solution": support_text,
            "decision": decision,
            "eval_score": score,
            "eval_issues": issue_str,
            "triage_msg": triage_text,
            "support_msg": support_text,
            "manager_msg": manager_text,
            "time_taken": time_taken
        }
        st.session_state.history.append(new_record)
        st.session_state.run_animation_data = {
            "run_id": f"run_{record_id}",
            "category": category,
            "priority": priority,
            "solution": support_text,
            "decision": decision,
            "record": new_record
        }
        st.session_state.selected_history_id = record_id
        
        time.sleep(3) # Let them admire the results
        st.rerun()
        
    elif run:
        st.warning("Please enter a customer complaint before submitting.")


# --- Selected History View ---
active_item = None
if st.session_state.selected_history_id is not None:
    for item in st.session_state.history:
        if item["id"] == st.session_state.selected_history_id:
            active_item = item
            break

if st.session_state.run_animation_data is not None:
    anim_data = st.session_state.run_animation_data
    render_pipeline_animation(
        category=anim_data["category"],
        priority=anim_data["priority"],
        solution=anim_data["solution"],
        decision=anim_data["decision"],
        run_id=anim_data["run_id"]
    )
    active_item = anim_data["record"]
else:
    if active_item is not None:
        render_pipeline_animation(
            category=active_item["category"],
            priority=active_item["priority"],
            solution=active_item["solution"],
            decision=active_item["decision"],
            run_id=f"static_{active_item['id']}"
        )
    else:
        render_pipeline_animation("Pending", "Pending", "Pending", "Pending", "idle")

# Metrics & History Flow
if active_item is not None:
    st.markdown("### Metrics & Audit Trail")
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    with m_col1:
        st.markdown(f'<div class="metric-tile"><div class="metric-tile-val" style="color: #FF6B35;">#{active_item["id"]}</div><div class="summary-lbl">Complaint ID</div></div>', unsafe_allow_html=True)
    with m_col2:
        st.markdown(f'<div class="metric-tile"><div class="metric-tile-val" style="color: #a78bfa;">{active_item["category"].upper()}</div><div class="summary-lbl">Category</div></div>', unsafe_allow_html=True)
    with m_col3:
        prio_color = "#f87171" if active_item['priority'] == "high" else ("#fbbf24" if active_item['priority'] == "medium" else "#34d399")
        st.markdown(f'<div class="metric-tile"><div class="metric-tile-val" style="color: {prio_color};">{active_item["priority"].upper()}</div><div class="summary-lbl">Priority</div></div>', unsafe_allow_html=True)
    with m_col4:
        dec_color = "#2ecc71" if "APPROVED" in active_item['decision'] else "#ef4444"
        st.markdown(f'<div class="metric-tile"><div class="metric-tile-val" style="color: {dec_color};">{active_item["decision"].replace("_", " ")}</div><div class="summary-lbl">Status</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='margin-top: 32px;'></div>", unsafe_allow_html=True)
    
    st.markdown(f'<div class="chat-bubble bubble-user"><div class="bubble-sender sender-user">👤 Customer</div><div>{active_item["complaint"]}</div></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="chat-bubble bubble-triage"><div class="bubble-sender sender-triage">🛡️ Triage Agent</div><div>{active_item["triage_msg"]}</div></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="chat-bubble bubble-support"><div class="bubble-sender sender-support">🛠️ Support Agent</div><div>{active_item["support_msg"]}</div></div>', unsafe_allow_html=True)
    
    m_bubble_cls = "bubble-manager-approved" if "APPROVED" in active_item['decision'] else "bubble-manager-rejected"
    m_sender_cls = "sender-manager-approved" if "APPROVED" in active_item['decision'] else "sender-manager-rejected"
    st.markdown(f'<div class="chat-bubble {m_bubble_cls}"><div class="bubble-sender {m_sender_cls}">⚖️ Manager Agent</div><div>{active_item["manager_msg"]}</div></div>', unsafe_allow_html=True)

    # Final Summary Card at the bottom of the history view too
    st.markdown(f"""
    <div class="summary-card">
        <div class="summary-item"><div class="summary-val">#{active_item['id']}</div><div class="summary-lbl">Audit ID</div></div>
        <div class="summary-item"><div class="summary-val">{active_item['eval_score']}/100</div><div class="summary-lbl">Quality Score</div></div>
        <div class="summary-item"><div class="summary-val" style="color: {dec_color}">{active_item['decision'].replace('_', ' ')}</div><div class="summary-lbl">Resolution</div></div>
        <div class="summary-item"><div class="summary-val">{active_item.get('time_taken', 'N/A')}s</div><div class="summary-lbl">Cycle Time</div></div>
    </div>
    """, unsafe_allow_html=True)


# --- Empty State ---
if not st.session_state.history and st.session_state.selected_history_id is None:
    st.markdown("""
    <div style="text-align: center; padding: 80px 20px; color: rgba(200, 200, 255, 0.2);">
        <div style="font-size: 3rem; margin-bottom: 20px;">🛡️</div>
        <div style="font-size: 1.2rem; font-weight: 600; color: rgba(200, 200, 255, 0.4);">System Ready for Orchestration</div>
        <div style="font-size: 0.9rem; margin-top: 8px;">Input a customer complaint above to begin the multi-agent audit.</div>
    </div>
    """, unsafe_allow_html=True)
