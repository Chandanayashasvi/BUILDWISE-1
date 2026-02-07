import streamlit as st
import pandas as pd
from groq import Groq
import json, re, os
import plotly.express as px
import datetime as dt

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="BuildWise",
    page_icon="🏗️",
    layout="wide"
)

# ---------------- STYLES ----------------
st.markdown("""
<style>
body { background:#f4f6f9; }

[data-testid="stSidebar"] {
background:linear-gradient(180deg,#1e3c72,#2a5298);
}

[data-testid="stSidebar"] * { color:white!important; }

.role-badge {
padding:8px 16px;
border-radius:20px;
background:#ff7a18;
color:white;
font-weight:bold;
display:inline-block;
margin-bottom:12px;
}

.stButton>button {
background:#ff7a18;
color:white;
border-radius:10px;
font-weight:bold;
}

.kpi {
background:linear-gradient(135deg,#ff7a18,#ffb347);
padding:22px;
border-radius:18px;
color:white;
text-align:center;
box-shadow:0 10px 25px rgba(0,0,0,0.15);
}
</style>
""", unsafe_allow_html=True)

# ---------------- GROQ ----------------
client = Groq(api_key=st.secrets["groq"]["api_key"])

# ---------------- USER STORAGE ----------------
USER_FILE = "users.json"

def load_users():
    if not os.path.exists(USER_FILE):
        return {}
    with open(USER_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)

# ---------------- SESSION INIT ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ---------------- HELPERS ----------------
def extract_json(text):
    try:
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        return json.loads(text[text.find("["):text.rfind("]")+1])
    except:
        return None

def ai_call(prompt, temp=0.2, tokens=400):
    r = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role":"user","content":prompt}],
        temperature=temp,
        max_tokens=tokens
    )
    return r.choices[0].message.content

def failure_probability(tasks, high_risk):
    return round(min(90, 25 + tasks*3 + high_risk*15), 1)

# ---------------- AUTH PAGE ----------------
def auth_page():
    st.title("🔐 BuildWise Access")

    tab1, tab2 = st.tabs(["Login", "Register"])
    users = load_users()

    with tab1:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("Login"):
            if u in users and users[u]["password"] == p:
                st.session_state.logged_in = True
                st.session_state.username = u
                st.session_state.role = users[u]["role"]
                st.rerun()
            else:
                st.error("Invalid credentials")

    with tab2:
        u = st.text_input("New Username")
        p = st.text_input("New Password", type="password")
        r = st.selectbox("Role", ["Executive","Project Manager","Site Engineer"])
        if st.button("Register"):
            if u in users:
                st.error("Username already exists")
            elif not u or not p:
                st.error("All fields required")
            else:
                users[u] = {"password": p, "role": r}
                save_users(users)
                st.success("Registered successfully! Please login.")

# ---------------- LOGOUT ----------------
def logout():
    st.session_state.clear()
    st.rerun()

# ---------------- MAIN APP ----------------
def main_app():
    role = st.session_state.role

    # ---------- SIDEBAR ----------
    st.sidebar.title("🏗️ BuildWise")
    st.sidebar.markdown(f"**User:** {st.session_state.username}")
    st.sidebar.markdown(f"**Role:** {role}")

    page = st.sidebar.radio(
        "Navigate",
        ["Home","Planning","Resources","Costs","Risk","Scenario","AI Help","Security","About"]
    )

    if st.sidebar.button("🚪 Logout"):
        logout()

    st.markdown(f'<div class="role-badge">Viewing As: {role}</div>', unsafe_allow_html=True)

    # ---------------- HOME ----------------
    if page == "Home":
        st.title("🏗️ BuildWise – AI Construction Intelligence")

        if role == "Executive":
            kpis = [("20%","ROI Increase"),("15%","Cost Reduced"),("30%","Risk Reduced"),("AI","Decision Engine")]
        elif role == "Project Manager":
            kpis = [("25%","Schedule Accuracy"),("18%","Budget Control"),("Live","Risk Alerts"),("AI","Planning Assistant")]
        else:
            kpis = [("40%","Rework Reduced"),("Live","Site Insights"),("Safer","Operations"),("AI","Site Support")]

        cols = st.columns(4)
        for col,(v,l) in zip(cols,kpis):
            col.markdown(f'<div class="kpi"><h2>{v}</h2><p>{l}</p></div>',True)

        st.image(
            ["static/images/construction1.jpg",
             "static/images/construction2.jpg",
             "static/images/construction3.jpg"],
            use_container_width=True
        )

    # ---------------- PLANNING ----------------
    elif page == "Planning":
        st.title("📅 AI Project Planning")
        name = st.text_input("Project Name")
        if st.button("Generate Schedule") and name:
            prompt = f"""
            RETURN JSON ARRAY ONLY.
            PROJECT:{name}
            FORMAT:[{{"Task":"Foundation","Start":1,"End":2,"Duration":2}}]
            """
            data = extract_json(ai_call(prompt,0.1,800))
            if data:
                df = pd.DataFrame(data)
                base = dt.date.today()
                df["Start Date"] = df["Start"].apply(lambda x: base+dt.timedelta(days=(x-1)*30))
                df["End Date"] = df["End"].apply(lambda x: base+dt.timedelta(days=(x-1)*30))
                st.dataframe(df,use_container_width=True)
                fig = px.timeline(df,x_start="Start Date",x_end="End Date",y="Task")
                fig.update_yaxes(autorange="reversed")
                st.plotly_chart(fig,use_container_width=True)

    # ---------------- RESOURCES ----------------
    elif page == "Resources":
        st.title("👷 Resource Intelligence")
        file = st.file_uploader("Upload Resource CSV", type="csv")
        if file:
            df = pd.read_csv(file)
            st.dataframe(df,use_container_width=True)
            if {"Resource","Quantity"}.issubset(df.columns):
                fig = px.pie(df,names="Resource",values="Quantity",hole=0.4)
                st.plotly_chart(fig,use_container_width=True)

    # ---------------- COSTS ----------------
    elif page == "Costs":
        st.title("💰 AI Cost Estimation")
        name = st.text_input("Project Name")
        if st.button("Estimate Costs") and name:
            prompt = f"""
            RETURN JSON ARRAY ONLY.
            PROJECT:{name}
            FORMAT:[{{"Item":"Labor","Estimated_Cost":60000,"Optimized_Cost":52000}}]
            """
            data = extract_json(ai_call(prompt,0.1,600))
            if data:
                df = pd.DataFrame(data)
                st.dataframe(df,use_container_width=True)
                savings = df["Estimated_Cost"].sum() - df["Optimized_Cost"].sum()
                st.metric("💸 AI Savings", f"${savings:,.0f}")

    # ---------------- RISK ----------------
    elif page == "Risk":
        st.title("⚠️ AI Risk Intelligence")
        name = st.text_input("Project Name")
        if st.button("Analyze Risks") and name:
            prompt = f"""
            RETURN JSON ARRAY ONLY.
            PROJECT:{name}
            FORMAT:[{{"Risk":"Delay","Likelihood":"High","Impact":"High","Mitigation":"Buffer"}}]
            """
            data = extract_json(ai_call(prompt,0.1,600))
            if data:
                df = pd.DataFrame(data)
                st.dataframe(df,use_container_width=True)
                high = len(df[df["Impact"]=="High"])
                fail = failure_probability(len(df),high)
                st.metric("📉 Failure Probability", f"{fail}%")
                st.progress(fail/100)

    # ---------------- SCENARIO ----------------
    elif page == "Scenario":
        st.title("🔮 What-If Scenario Simulator")
        delay = st.slider("Delay (months)",0,6,1)
        cost = st.slider("Cost Increase (%)",0,30,5)
        impact = max(0, 100 - (delay*10 + cost))
        st.metric("Impact Score", impact)
        st.success("Scenario OK" if impact >= 60 else "⚠️ High Risk Scenario")

    # ---------------- AI HELP ----------------
    elif page == "AI Help":
        st.title("🤖 BuildWise Help Assistant")
        if "chat" not in st.session_state:
            st.session_state.chat = []
        for m in st.session_state.chat:
            with st.chat_message(m["role"]):
                st.markdown(m["content"])
        q = st.chat_input("Ask for help...")
        if q:
            st.session_state.chat.append({"role":"user","content":q})
            with st.chat_message("assistant"):
                a = ai_call(f"Help a {role} user: {q}",0.4,200)
                st.markdown(a)
                st.session_state.chat.append({"role":"assistant","content":a})

    # ---------------- SECURITY ----------------
    elif page == "Security":
        st.title("🔐 Security & Trust Center")
        st.success("Authentication, sessions, and role-based access enabled")

    # ---------------- ABOUT ----------------
    elif page == "About":
        st.title("ℹ️ About BuildWise")
        st.markdown("""
        **BuildWise** is an AI-powered construction intelligence platform
        that adapts insights to Executives, Project Managers, and Site Engineers.
        """)
        st.image("static/images/construction2.jpg",use_container_width=True)

# ---------------- ROUTER ----------------
if not st.session_state.logged_in:
    auth_page()
else:
    main_app()
