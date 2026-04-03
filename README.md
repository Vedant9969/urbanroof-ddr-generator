UrbanRoof DDR Generator
AI-powered system that converts raw site inspection documents into a structured, client-ready Detailed Diagnostic Report (DDR).
What it does
Upload a Visual Inspection Report (PDF) + Thermal Imaging Report (PDF)
AI extracts all text and images from both documents
Claude analyses, merges, and structures the findings
A professional DDR PDF is generated with images placed in the correct sections
DDR Output Structure
Property Issue Summary
Area-wise Observations (with supporting images)
Probable Root Causes
Severity Assessment (CRITICAL / HIGH / MODERATE / LOW)
Recommended Actions (IMMEDIATE / URGENT / PLANNED)
Additional Notes
Missing or Unclear Information
Setup
```bash
pip install -r requirements.txt
```
Run
```bash
# Set your API key
export ANTHROPIC_API_KEY=sk-ant-...

# Launch the app
streamlit run app.py
```
Or enter the API key directly in the web UI.
Project Structure
```
ddr_system/
├── app.py          # Streamlit web UI
├── extractor.py    # PDF text + image extraction (PyMuPDF)
├── analyzer.py     # Claude API integration → structured DDR JSON
├── renderer.py     # DDR PDF generation (ReportLab)
└── requirements.txt
```
Sample Documents
Sample Inspection and Thermal reports for Nexus Commercial Tower (Pune) are included for testing.
Tech Stack
Frontend: Streamlit
AI: Anthropic Claude (claude-opus-4-5) with vision
PDF Parsing: PyMuPDF (fitz)
PDF Generation: ReportLab
Image Processing: Pillow
Rules Followed
Never invents facts not in the documents
Missing info → explicitly written as "Not Available"
Conflicting info → flagged in the report
Works on any similar inspection + thermal report pair