from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List
from .qa_engine.py import KnowledgeBase

app = FastAPI()
kb = KnowledgeBase()
TEST_CASES = []

class TestGenReq(BaseModel):
    num_cases: int

class ScriptReq(BaseModel):
    test_case_id: int


@app.post("/upload-support-docs")
async def upload_docs(files: List[UploadFile] = File(...)):
    for f in files:
        content = (await f.read()).decode()
        kb.add_support_doc(f.filename, content)
    return {"message": "Support docs uploaded"}


@app.post("/upload-checkout-html")
async def upload_html(file: UploadFile = File(...)):
    content = (await file.read()).decode()
    kb.set_checkout_html(content)
    return {"message": "checkout.html uploaded"}


@app.post("/build-kb")
async def build():
    kb.build()
    return {"message": "Knowledge base built"}


@app.post("/generate-test-cases")
async def gen_tc(req: TestGenReq):
    global TEST_CASES
    TEST_CASES = kb.generate_test_cases(req.num_cases)
    return {"test_cases": TEST_CASES}


@app.post("/generate-script")
async def gen_script(req: ScriptReq):
    tc = next((t for t in TEST_CASES if t["id"] == req.test_case_id), None)
    if not tc:
        raise HTTPException(404, "Test case not found")
    script = kb.generate_script(tc)
    return {"script": script}
