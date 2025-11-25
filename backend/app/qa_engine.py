import subprocess
import json

class KnowledgeBase:
    def __init__(self):
        self.support_docs = []
        self.checkout_html = ""
        self.built = False

    def add_support_doc(self, name, content):
        self.support_docs.append({"name": name, "content": content})

    def set_checkout_html(self, content):
        self.checkout_html = content

    def build(self):
        if not self.support_docs or not self.checkout_html:
            raise ValueError("Upload docs + checkout.html first")
        self.built = True

    def _context(self):
        docs = "\n\n".join(
            [f"### Doc: {d['name']}\n{d['content']}" for d in self.support_docs]
        )
        return f"""
YOU ARE A QA AGENT.
USE ONLY THE INFORMATION BELOW.
DO NOT HALLUCINATE ANY FEATURE.

=== SUPPORT DOCUMENTS ===
{docs}

=== CHECKOUT.HTML ===
{self.checkout_html}
"""

    def _run_ollama(self, prompt, model="llama3"):
        result = subprocess.run(
            ["ollama", "run", model],
            input=prompt.encode("utf-8"),
            stdout=subprocess.PIPE
        )
        return result.stdout.decode("utf-8")

    def generate_test_cases(self, num=5):
        prompt = f"""
{self._context()}

Generate {num} STRICT JSON test cases in format:

[
 {{
   "id": 1,
   "title": "...",
   "description": "...",
   "preconditions": ["..."],
   "steps": ["..."],
   "expected_result": "..."
 }},
 ...
]

DO NOT ADD ANY TEXT OUTSIDE JSON.
"""
        output = self._run_ollama(prompt)
        return json.loads(output)

    def generate_script(self, test_case):
        prompt = f"""
{self._context()}

Using ONLY the test case below:

{json.dumps(test_case, indent=2)}

Generate a Python Selenium script.
Do NOT hallucinate fields not present in checkout.html.
Output ONLY Python code.
"""
        code = self._run_ollama(prompt)
        return code
