# frontend/streamlit_app.py
import streamlit as st
import requests

BACKEND_URL = "http://localhost:8001"

st.set_page_config(page_title="Autonomous QA Agent", layout="wide")

st.title("🧪 Autonomous QA Agent for Test Case & Script Generation")

st.markdown(
    """
This tool:
1. Ingests your **support documents** and **checkout.html**  
2. Builds a **knowledge base** ("testing brain")  
3. Generates **test cases** grounded in those documents  
4. Converts a selected test case into a **Python Selenium script**
"""
)

# --- Section 1: Upload documents and HTML ---
st.header("1. Upload Support Documents and checkout.html")

with st.form("upload_form"):
    support_files = st.file_uploader(
        "Upload 3–5 support documents (specs, UX guidelines, API docs, etc.)",
        type=["txt", "md", "pdf", "docx", "json"],
        accept_multiple_files=True,
        key="support_docs",
    )
    checkout_file = st.file_uploader(
        "Upload checkout.html",
        type=["html"],
        key="checkout_html",
    )
    submitted = st.form_submit_button("Upload")

if submitted:
    if support_files:
        files = [("files", (f.name, f.read(), f.type or "text/plain")) for f in support_files]
        res = requests.post(f"{BACKEND_URL}/upload-support-docs", files=files)
        if res.ok:
            st.success(res.json().get("message"))
        else:
            st.error(f"Error uploading support docs: {res.text}")

    if checkout_file:
        files = [("file", (checkout_file.name, checkout_file.read(), checkout_file.type or "text/html"))]
        res = requests.post(f"{BACKEND_URL}/upload-checkout-html", files=files)
        if res.ok:
            st.success(res.json().get("message"))
        else:
            st.error(f"Error uploading checkout.html: {res.text}")

# --- Section 2: Build Knowledge Base ---
st.header("2. Build Knowledge Base")

if st.button("Build Knowledge Base"):
    res = requests.post(f"{BACKEND_URL}/build-knowledge-base")
    if res.ok:
        st.success(res.json().get("message"))
    else:
        st.error(f"Error building knowledge base: {res.text}")

# --- Section 3: Generate Test Cases ---
st.header("3. Generate Test Cases")

col1, col2 = st.columns([1, 3])

with col1:
    num_cases = st.number_input("Number of test cases", min_value=1, max_value=20, value=5)

if st.button("Generate Test Cases"):
    with st.spinner("Generating test cases..."):
        res = requests.post(
            f"{BACKEND_URL}/generate-test-cases",
            json={"num_cases": int(num_cases)},
        )
    if res.ok:
        data = res.json()
        st.session_state["test_cases"] = data.get("test_cases", [])
        st.success(f"Generated {len(st.session_state['test_cases'])} test case(s).")
    else:
        st.error(f"Error generating test cases: {res.text}")

test_cases = st.session_state.get("test_cases", [])

if test_cases:
    st.subheader("Generated Test Cases")
    # Display a table of id & title
    for tc in test_cases:
        with st.expander(f"TC-{tc.get('id')}: {tc.get('title')}"):
            st.write("**Description:**", tc.get("description"))
            st.write("**Preconditions:**")
            st.write(tc.get("preconditions"))
            st.write("**Steps:**")
            st.write(tc.get("steps"))
            st.write("**Expected Result:**", tc.get("expected_result"))

    # --- Section 4: Generate Script for Selected Test Case ---
    st.header("4. Generate Selenium Script")

    tc_ids = [tc.get("id") for tc in test_cases]
    selected_id = st.selectbox("Select Test Case ID", tc_ids)

    if st.button("Generate Selenium Script for Selected Test Case"):
        with st.spinner("Generating Selenium script..."):
            res = requests.post(
                f"{BACKEND_URL}/generate-script",
                json={"test_case_id": selected_id},
            )
        if res.ok:
            script = res.json().get("script", "")
            st.success("Selenium script generated.")
            st.code(script, language="python")

            # Offer download
            st.download_button(
                label="Download script as test_script.py",
                data=script,
                file_name=f"test_case_{selected_id}.py",
                mime="text/x-python",
            )
        else:
            st.error(f"Error generating script: {res.text}")
else:
    st.info("Generate test cases to see them here.")
