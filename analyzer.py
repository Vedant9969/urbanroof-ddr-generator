"""
analyzer.py
FastRouter (OpenAI-compatible) DDR generator
"""

import json
import re
from openai import OpenAI

# 🔥 YOUR PROMPT
DDR_PROMPT = """
Based on the Visual Inspection Report and Thermal Imaging Report provided above, generate a complete DDR (Detailed Diagnostic Report).

Your response must be a single valid JSON object with exactly this structure:

{
  "property_info": {
    "property_name": "...",
    "address": "...",
    "inspection_date": "...",
    "report_ref": "...",
    "client": "..."
  },
  "property_issue_summary": "A clear 2-3 paragraph executive summary.",
  "area_observations": [
    {
      "area": "Area name",
      "observations": ["observation 1", "observation 2"],
      "thermal_findings": "Thermal findings or 'No thermal data available'",
      "inspection_image_indices": [0],
      "thermal_image_indices": [0]
    }
  ],
  "probable_root_causes": [
    {
      "issue": "Issue name",
      "root_cause": "Explanation"
    }
  ],
  "severity_assessment": [
    {
      "issue": "Issue name",
      "area": "Location",
      "severity": "CRITICAL | HIGH | MODERATE | LOW",
      "reasoning": "Reason"
    }
  ],
  "recommended_actions": [
    {
      "priority": "IMMEDIATE | URGENT | PLANNED",
      "action": "Action",
      "area": "Area"
    }
  ],
  "additional_notes": [],
  "missing_or_unclear": [],
  "conflicts": []
}

STRICT RULES:
- Do NOT invent facts
- If missing → "Not Available"
- If conflict → mention it
- Merge both reports logically
- Return ONLY JSON
"""

# 🔥 MAIN FUNCTION
def generate_ddr_json(inspection_text: str, thermal_text: str) -> dict:

    # ✅ YOUR API KEY (HARDCODED FOR NOW)
    api_key = "sk-v1-17ecc8eb35a406abe11fc7b03af3c7eaa383b8ef7bfa291be9aecaf69f5a8150"

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.fastrouter.ai/v1"
    )

    prompt = f"""
Visual Inspection Report:
{inspection_text}

Thermal Imaging Report:
{thermal_text}

{DDR_PROMPT}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    raw_text = response.choices[0].message.content.strip()

    # 🧹 Clean JSON
    raw_text = re.sub(r"^```json\s*", "", raw_text)
    raw_text = re.sub(r"\s*```$", "", raw_text)
    raw_text = raw_text.strip()

    try:
        ddr = json.loads(raw_text)
    except json.JSONDecodeError:
        print("❌ JSON parsing failed. Raw output:")
        print(raw_text)
        raise

    return ddr