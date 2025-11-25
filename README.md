# Autonomous QA Agent for Test Case & Selenium Script Generation

This project implements an autonomous **QA Agent** that:

- Ingests **support documents** (specs, UX guidelines, API docs, etc.)
- Ingests the target page **checkout.html**
- Builds a **knowledge base** (“testing brain”)
- Generates **test cases** grounded strictly in the provided documents
- Converts selected test cases into **Python Selenium scripts** for automated testing

All test reasoning is based **only** on the uploaded documents and HTML.  
No hallucinated features or fields are allowed.

---

## 1. Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: Streamlit
- **LLM**: Local, free model via **Ollama** (e.g. `llama3`)
- **Automation**: Python + Selenium (scripts generated as output)

---

## 2. Setup Instructions

### 2.1 Prerequisites

- Python **3.9 – 3.12**
- Git (optional but recommended)
- [Ollama](https://ollama.com/download) installed (for free local LLM)

After installing Ollama, pull a model (e.g. llama3):

```bash
ollama pull llama3
```
### 2.2 Create and Activate Virtual Environment

From the project root (e.g. QA Agent/):
```
python -m venv venv
```

Activate the environment:
Windows (PowerShell):
```
venv\Scripts\activate

```
macOS / Linux:
```
source venv/bin/activate
```
### 2.3 Install Dependencies
```
pip install -r requirements.txt
```

### requirements.txt typically includes:
```
fastapi

uvicorn

pydantic

python-multipart

streamlit

requests
```

(No paid APIs, no OpenAI dependency.)

## 3. How to Run FastAPI + Streamlit
### 3.1 Start the FastAPI Backend

From the project root:
```
uvicorn backend.app.main:app --reload --port 8001
```

FastAPI will run at: http://localhost:8001
```
Interactive API docs: http://localhost:8001/docs
```
### 3.2 Start the Streamlit Frontend

In a new terminal (with the same venv activated):

```
streamlit run frontend/streamlit_app.py
```

Streamlit UI will open at: http://localhost:8501

## 4. Usage Examples (End-to-End Flow)

Once the Streamlit UI is open:

### Step 1 — Upload Support Documents

- Go to “Upload Support Documents and checkout.html” section.

-Upload 3–5 support documents such as:

- spec.md — product / feature specification

- ux_guidelines.md — UI/UX rules and patterns

- api_contract.md — API endpoints and responses

- edge_cases.md — known tricky scenarios

These documents are used as the only source of truth for test case generation.

### Step 2 — Upload checkout.html

- In the same section, upload the checkout.html file.

- This file represents the UI under test (target web page).

- The agent uses this HTML to:

Understand fields, buttons and structure

Ensure Selenium selectors match real elements

### Step 3 — Build Knowledge Base

- Click the “Build Knowledge Base” button.

- The backend validates that:

At least one support document was uploaded

checkout.html was provided

- On success, UI shows something like: “Knowledge Base Built”.

### Step 4 — Generate Test Cases

- Go to the “Generate Test Cases” section.

- Choose how many test cases to generate (e.g. 5).

- Click “Generate Test Cases”.

- The backend:

Sends support docs + HTML + instructions to the local LLM (via Ollama)

Requests strict JSON output with:
```
id

title

description

preconditions

steps

expected_result
```
- The UI shows a list of generated test cases.

You can expand each test case to view full details.

### Step 5 — Generate Selenium Script for a Test Case

- Go to the “Generate Selenium Script” section.

- Select a test case by its ID from the dropdown.

- Click “Generate Selenium Script for Selected Test Case”.

- The backend:

Sends the chosen test case + knowledge base context to the LLM

Asks it to output a full Python Selenium script that:

Uses Selenium WebDriver with Chrome

Uses selectors (By.ID, By.NAME, etc.) that exist in checkout.html

Implements all the test steps

Includes at least one assertion for the expected result

The UI displays the generated Python code.

You can also download the script as a .py file and run it locally.

## 5. Explanation of Included Support Documents

The assets/ directory typically contains:

### 5.1 checkout.html

The HTML file for the Checkout page.

Contains:

- Form fields (e.g. name, email, address, payment info)

- Buttons (e.g. Continue, Pay, Cancel)

- Possible error message placeholders or labels

Used to:

Ground test cases in real UI elements

Ensure Selenium selectors are valid

### 5.2 spec.md (Product Specification)

- High-level and detailed feature description of the checkout flow.

Common contents:

- Required fields

- Validation rules (e.g. email format, required inputs)

- Business rules (e.g. total calculation, coupon application)

- Navigation behavior (e.g. redirect on success)

### 5.3 ux_guidelines.md (UI/UX Guidelines)

UI and UX requirements, such as:

How error messages are shown (inline, toast, modal, etc.)

Button states (enabled/disabled based on inputs)

Form layout, labels, and placeholders

Used by the agent to create test cases focusing on user experience quality.

### 5.4 api_contract.md (API Contract)

- Describes backend communication for the checkout flow:

- Endpoint names and HTTP methods

- Request payload structure

- Response structure (success + error)

- Possible error codes and messages

- Inspires test cases like:

- Handling failed payment responses

- Timeout scenarios

- Server-side validation errors


