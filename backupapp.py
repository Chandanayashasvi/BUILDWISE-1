import streamlit as st
import pandas as pd
from groq import Groq

# Initialize Groq client
client = Groq(api_key=st.secrets["groq"]["api_key"])

st.title("BuildWise - AI Construction Planner")
st.write("Automate project schedules, resources, cost, and risk analysis.")

# Input project name
project_name = st.text_input("Enter Project Name:")

# Generate project schedule using Groq LLM
if st.button("Generate Schedule") and project_name:
    # Chat completion API
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",  # Or your supported Groq model
        messages=[
            {"role": "system", "content": "You are an AI construction planner."},
            {"role": "user", "content": f"Generate a construction schedule for {project_name}"}
        ],
        temperature=0.3,
        max_tokens=300
    )

    # Extract the text from response
    schedule = response.choices[0].message.content
    st.write("### AI-Generated Schedule")
    st.write(schedule)

# Upload resource CSV
resource_file = st.file_uploader("Upload Resource Data (CSV)", type=["csv"])
if resource_file:
    df = pd.read_csv(resource_file)
    st.write("### Resources")
    st.dataframe(df)

