import streamlit as st
import requests

API_BASE = "http://localhost:8000/api/v1"

st.set_page_config(page_title="Entity Resolution Dashboard", layout="wide")
st.title("Enterprise Entity Resolution Platform")

if "records" not in st.session_state:
    try:
        response = requests.get(f"{API_BASE}/records", timeout=5)
        st.session_state["records"] = response.json() if response.ok else []
    except Exception:
        st.session_state["records"] = []

st.subheader("Source records")
if st.session_state["records"]:
    st.dataframe(st.session_state["records"], use_container_width=True)
else:
    st.info("No records available yet. Seed data or call the API to create sample records.")

left_id = st.selectbox("Left record", [record["entity_id"] for record in st.session_state["records"]], index=0 if st.session_state["records"] else None)
right_id = st.selectbox("Right record", [record["entity_id"] for record in st.session_state["records"]], index=1 if len(st.session_state["records"]) > 1 else 0)

if st.button("Run matching") and left_id and right_id:
    left = next(record for record in st.session_state["records"] if record["entity_id"] == left_id)
    right = next(record for record in st.session_state["records"] if record["entity_id"] == right_id)
    response = requests.post(f"{API_BASE}/matching", json={"left": left, "right": right}, timeout=10)
    if response.ok:
        result = response.json()
        st.success(f"Confidence: {result['confidence']} | Status: {result['status']}")
        st.write(result)
    else:
        st.error(response.text)
