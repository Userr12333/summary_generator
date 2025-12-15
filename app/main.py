import json
import io
import logging
import time
import re
from PyPDF2 import PdfReader
from docx import Document
import pdfplumber
from openai import OpenAI
from app.config.settings import openai_key

# ==============================
# Logging Setup
# ==============================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ==============================
# Prompt Templates
# ==============================
BASE_INSTRUCTIONS = (
    "You are a senior data analyst and strategist. "
    "Generate well-structured, professional content without any markdown formatting symbols. "
    "Follow the tone instructions precisely and ensure each section has distinct content."
)

# Tone-specific instructions
TONE_INSTRUCTIONS = {
    "formal": (
        "Use a formal, professional tone with complete sentences and proper grammar. "
        "Avoid contractions and colloquial language. Use precise technical terminology. "
        "Structure content with clear logical flow and proper paragraph transitions."
    ),
    "concise": (
        "Be concise and direct. Use short sentences and bullet points where appropriate. "
        "Remove any unnecessary words or phrases. Focus on key information and actionable items. "
        "Avoid repetition and redundant explanations."
    ),
    "analytical": (
        "Provide a detailed analytical perspective with deep insights. "
        "Include reasoning, evidence, and potential implications for each point. "
        "Use a structured approach with clear logical flow. "
        "Explain the 'why' behind each point and its significance."
    )
}

PROMPT_SUMMARY = """
Based on the text below, create a professional Executive Summary (250-300 words).
Tone Instruction: {tone_instruction}
Requirements:
1. Summarize the purpose, scope, main features, analytical methods, and core outcomes
2. Highlight the most important aspects and value proposition
3. Maintain a consistent {tone} tone throughout
4. Do not use any markdown formatting symbols like #, *, -, or >
5. Return only plain text with proper paragraphs

Instructions: {base}
Text: {text}
"""

PROMPT_KEY_FINDINGS = """
You are an expert analyst. Based on the document text, generate 5-7 key findings.
Tone Instruction: {tone_instruction}
Requirements:
1. Each finding should be a clear, evidence-based statement
2. Focus on the most significant discoveries from the text
3. Maintain a {tone} tone throughout
4. Do not use any markdown formatting symbols
5. Return findings separated by double newlines
6. Return bullet points using hyphens (-) or numbered format
7. Ensure there are 10–15 points

Format for each finding:
[Clear statement of the finding]
[Brief explanation of its significance]

Instructions: {base}
Text: {text}
"""

PROMPT_INSIGHTS = """
You are an expert analyst. Based on the document text, generate 7-10 detailed insights.
Tone Instruction: {tone_instruction}
Requirements:
1. Each insight should provide deeper analysis than key findings
2. Include significance, evidence, and potential implications
3. Maintain a {tone} tone throughout
4. Do not use any markdown formatting symbols
5. Return insights separated by double newlines
6. Return bullet points using hyphens (-) or numbered format
7. Ensure there are 10–15 points


Format for each insight:
[Insight statement]
[Significance/impact explanation]
[Supporting evidence from text]
[Potential implications/actions]

Instructions: {base}
Text: {text}
"""

PROMPT_RECS = """
You are a strategic consultant. Based on the text below, generate 5-7 actionable recommendations in valid JSON format.
Tone Instruction: {tone_instruction}
Requirements:
1. Return only a pure JSON array (no markdown, no explanation)
2. Each object must include "recommendation", "owner", and "90d_milestone"
3. Use phrasing appropriate for the {tone} tone
4. Include specific, measurable actions
5. Avoid single quotes or extra formatting

Example:
[
  {{"recommendation": "Implement real-time analytics dashboard", "owner": "Data Engineering", "90d_milestone": "Deploy by Q3"}},
  {{"recommendation": "Conduct user surveys", "owner": "Product Team", "90d_milestone": "Complete by Q2"}}
]

Text: {text}
"""

# ==============================
# Utility: Text Extraction
# ==============================
def extract_text(file_bytes, file_name):
    """Extract text from PDF or DOCX files."""
    logger.info(f"Starting text extraction for {file_name} ({len(file_bytes)} bytes)")
    try:
        if file_name.endswith(".pdf"):
            text = ""
            try:
                pdf_reader = PdfReader(io.BytesIO(file_bytes))
                for page in pdf_reader.pages:
                    page_text = page.extract_text() or ""
                    text += page_text + "\n"
            except Exception as e:
                logger.warning(f"PyPDF2 failed, retrying with pdfplumber: {e}")
                with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                    text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        elif file_name.endswith(".docx"):
            doc = Document(io.BytesIO(file_bytes))
            text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        else:
            raise ValueError(f"Unsupported file format: {file_name}")
        if not text.strip():
            raise ValueError("No text could be extracted from file.")
        logger.info(f"Text extraction completed, {len(text)} characters.")
        return text
    except Exception as e:
        logger.error(f"Text extraction failed: {e}", exc_info=True)
        raise

# ==============================
# Utility: OpenAI Interaction
# ==============================
def generate_with_openai(prompt, model="gpt-4o-mini", temperature=0.4, max_tokens=800, retries=3, backoff_factor=2):
    """Call OpenAI API with retry logic."""
    logger.info(f"Calling OpenAI model={model} | prompt preview: {prompt[:120]}...")
    for attempt in range(retries):
        try:
            client = OpenAI(api_key=openai_key)
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a highly skilled analyst specializing in summarization and insight generation."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            content = response.choices[0].message.content.strip()
            logger.debug(f"OpenAI response received: {content[:200]}...")
            return content
        except Exception as e:
            wait = backoff_factor ** attempt
            logger.error(f"OpenAI call failed (attempt {attempt + 1}/{retries}): {e}")
            if attempt < retries - 1:
                time.sleep(wait)
            else:
                raise

# ==============================
# Clean text by removing formatting symbols
# ==============================
def clean_text(text):
    """Clean text while preserving structured numbering and spacing (Finding 1, Insight 2, etc.)."""
    if not text:
        return text

    # Remove markdown headers (##, ###, etc.)
    text = re.sub(r'^\s*#{1,6}\s+', '', text, flags=re.MULTILINE)

    # Remove bold/italic markers (**, *, _)
    text = re.sub(r'[\*_]{1,2}(.*?)\1', r'\1', text)

    # Remove markdown-style bullets (*, -, +) but keep numbered labels like "Finding 1:" or "1."
    text = re.sub(r'^\s*[\-\*\+]\s+', '', text, flags=re.MULTILINE)

    # Remove inline code backticks
    text = re.sub(r'`{1,3}(.*?)`{1,3}', r'\1', text)

    # Remove HTML tags
    text = re.sub(r'<.*?>', '', text)

    # Preserve paragraph breaks — replace 3+ newlines with exactly 2
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Trim trailing spaces
    text = re.sub(r'[ \t]+$', '', text, flags=re.MULTILINE)

    return text.strip()


# ==============================
# Report Generation
# ==============================
def generate_summary_and_insights(text, tone):
    logger.info(f"Generating report (tone={tone}, input length={len(text)})")
    try:
        MAX_CHARS = 20000
        if len(text) > MAX_CHARS:
            logger.warning(f"Text truncated to {MAX_CHARS} chars from {len(text)}")
            text = text[:MAX_CHARS]

        # Get tone-specific instructions
        tone_instruction = TONE_INSTRUCTIONS.get(tone, "")

        # --- Executive Summary ---
        prompt_summary = PROMPT_SUMMARY.format(
            base=BASE_INSTRUCTIONS,
            text=text,
            tone_instruction=tone_instruction,
            tone=tone
        )
        summary = generate_with_openai(prompt_summary, model="gpt-4o-mini", temperature=0.3, max_tokens=600)
        summary = clean_text(summary)

        # --- Key Findings ---
        prompt_key_findings = PROMPT_KEY_FINDINGS.format(
            base=BASE_INSTRUCTIONS,
            text=text,
            tone_instruction=tone_instruction,
            tone=tone
        )
        key_findings = generate_with_openai(prompt_key_findings, model="gpt-4o-mini", temperature=0.4, max_tokens=800)
        key_findings = clean_text(key_findings)

        # --- Insights ---
        prompt_insights = PROMPT_INSIGHTS.format(
            base=BASE_INSTRUCTIONS,
            text=text,
            tone_instruction=tone_instruction,
            tone=tone
        )
        insights = generate_with_openai(prompt_insights, model="gpt-4o-mini", temperature=0.5, max_tokens=1000)
        insights = clean_text(insights)

        # --- Recommendations (JSON) ---
        prompt_recs = PROMPT_RECS.format(
            text=text,
            tone_instruction=tone_instruction,
            tone=tone
        )
        recs_raw = generate_with_openai(prompt_recs, model="gpt-4o-mini", temperature=0.5, max_tokens=1000)

        # --- Parse JSON safely ---
        try:
            # Clean the JSON response
            recs_clean = recs_raw.strip()
            if recs_clean.startswith("```json"):
                recs_clean = recs_clean.replace("```json", "").replace("```", "").strip()
            elif recs_clean.startswith("```"):
                recs_clean = recs_clean.replace("```", "").strip()

            # Parse JSON
            recs = json.loads(recs_clean)
            if not isinstance(recs, list):
                logger.error("Recommendations is not a valid list")
                recs = [{"recommendation": "Unable to generate recommendations", "owner": "N/A", "90d_milestone": "N/A"}]
            elif not recs:
                logger.error("Recommendations list is empty")
                recs = [{"recommendation": "No recommendations generated", "owner": "N/A", "90d_milestone": "N/A"}]
            else:
                for r in recs:
                    r.setdefault("recommendation", "N/A")
                    r.setdefault("owner", "N/A")
                    r.setdefault("90d_milestone", "N/A")
                    # Clean recommendation text
                    if isinstance(r.get("recommendation"), str):
                        r["recommendation"] = clean_text(r["recommendation"])
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse recommendations as JSON: {str(e)}")
            recs = [{"recommendation": f"Error generating recommendations: {str(e)}", "owner": "N/A", "90d_milestone": "N/A"}]

        return {
            "Executive Summary": summary,
            "Key Findings": key_findings,
            "Insights": insights,
            "Recommendations": recs,
        }
    except Exception as e:
        logger.error(f"Report generation failed: {e}", exc_info=True)
        raise

# ==============================
# DOCX Export
# ==============================
def export_to_docx(data):
    """Export generated report to DOCX."""
    logger.info("Exporting report to DOCX")
    try:
        doc = Document()
        doc.add_heading("AI-Generated Report", level=1)

        def add_heading(title):
            h = doc.add_heading(title, level=2)
            for run in h.runs:
                run.bold = True

        # --- Executive Summary ---
        add_heading("Executive Summary")
        doc.add_paragraph(data.get("Executive Summary", ""))

        # --- Key Findings ---
        add_heading("Key Findings")
        if data.get("Key Findings"):
            findings = [f.strip() for f in data["Key Findings"].split('\n\n') if f.strip()]
            for finding in findings:
                doc.add_paragraph(finding, style='ListBullet')
        else:
            doc.add_paragraph("No key findings generated.")

        # --- Insights ---
        add_heading("Insights")
        if data.get("Insights"):
            insights = [i.strip() for i in data["Insights"].split('\n\n') if i.strip()]
            for insight in insights:
                doc.add_paragraph(insight, style='ListBullet')
        else:
            doc.add_paragraph("No insights generated.")

        # --- Recommendations ---
        add_heading("Recommendations")
        for idx, r in enumerate(data.get("Recommendations", []), start=1):
            doc.add_paragraph(
                f"Recommendation {idx}: {r.get('recommendation')}\n"
                f"Owner: {r.get('owner')}\n"
                f"90-Day Milestone: {r.get('90d_milestone')}",
                style='ListBullet'
            )

        f = io.BytesIO()
        doc.save(f)
        f.seek(0)
        logger.info("DOCX export completed successfully")
        return f.getvalue()

    except Exception as e:
        logger.error(f"DOCX export failed: {e}", exc_info=True)
        raise
