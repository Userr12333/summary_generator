import streamlit as st
from app.main import extract_text, generate_summary_and_insights, export_to_docx

# Set page config with a clean layout
st.set_page_config(
    page_title="AI Report Summarizer",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS with bright, light theme
st.markdown("""
    <style>
    /* Base styles with very light background */
    body {
        color: #1a1a1a;
        background: linear-gradient(135deg, #fdfbfb 0%, #f0f4ff 100%);
    }
    .stApp {
        background: linear-gradient(135deg, #fdfbfb 0%, #f0f4ff 100%);
    }
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 28px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4) !important;
        transition: all 0.3s ease !important;
    }
    .stButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6) !important;
    }
    .stSelectbox, .stFileUploader {
        background-color: #ffffff !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08) !important;
    }
    .stSelectbox label, .stFileUploader label {
        color: #2d3748 !important;
        font-weight: 700 !important;
        font-size: 1.1em !important;
    }

    /* Container styles with bright, elevated design */
    .report-container {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
        border-radius: 16px;
        padding: 32px;
        margin-bottom: 30px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
        border: 2px solid #e6e9ff;
    }

    /* Section titles with vibrant gradient */
    .section-title {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 1.8em;
        font-weight: 800;
        margin-bottom: 24px;
        padding-bottom: 12px;
        border-bottom: 4px solid #667eea;
    }

    /* Content styles with bright, readable text */
    .content-paragraph {
        margin-bottom: 18px;
        line-height: 1.8;
        color: #2d3748;
        font-size: 1.1em;
        font-weight: 500;
    }

    /* Item containers with bright, colorful accents */
    .item-container {
        margin-bottom: 24px;
        padding: 24px;
        background: linear-gradient(135deg, #fff5f5 0%, #fffaf0 100%);
        border-radius: 12px;
        border-left: 6px solid #f093fb;
        box-shadow: 0 4px 12px rgba(240, 147, 251, 0.15);
    }

    .item-title {
        font-weight: 700;
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 12px;
        font-size: 1.3em;
    }

    .item-content {
        margin-bottom: 8px;
        line-height: 1.7;
        color: #4a5568;
        margin-left: 15px;
        font-weight: 500;
    }

    /* Insight specific styles with bright cyan accent */
    .insight-item {
        margin-bottom: 24px;
        padding: 24px;
        background: linear-gradient(135deg, #e0f7ff 0%, #f0f9ff 100%);
        border-radius: 12px;
        border-left: 6px solid #4facfe;
        box-shadow: 0 4px 12px rgba(79, 172, 254, 0.2);
    }

    .insight-title {
        font-weight: 700;
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 12px;
        font-size: 1.3em;
    }

    .insight-detail {
        margin-left: 15px;
        margin-bottom: 8px;
        color: #2c5282;
        line-height: 1.7;
        font-weight: 500;
    }

    /* Recommendation styles with bright green accent */
    .recommendation {
        background: linear-gradient(135deg, #d4fc79 0%, #96e6a1 100%);
        border-left: 6px solid #38ef7d;
        padding: 24px;
        margin-bottom: 24px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(56, 239, 125, 0.2);
    }

    .rec-title {
        font-weight: 700;
        color: #22543d;
        margin-bottom: 12px;
        font-size: 1.3em;
    }

    .rec-detail {
        color: #2f855a;
        margin-bottom: 6px;
        font-weight: 600;
    }

    /* Tone indicator styles with vibrant colors */
    .tone-indicator {
        display: inline-block;
        padding: 8px 18px;
        border-radius: 20px;
        font-size: 0.95em;
        font-weight: 700;
        margin-left: 12px;
        vertical-align: middle;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }

    .tone-formal {
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
        color: #2d3748;
        border: 2px solid #a8edea;
    }

    .tone-concise {
        background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
        color: #744210;
        border: 2px solid #fcb69f;
    }

    .tone-analytical {
        background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
        color: #742a2a;
        border: 2px solid #fecfef;
    }

    /* Empty section styles */
    .empty-section {
        color: #718096;
        font-style: italic;
        padding: 20px;
        text-align: center;
        background: linear-gradient(135deg, #fafafa 0%, #f5f5f5 100%);
        border-radius: 8px;
        font-weight: 500;
    }

    /* Success and error message styling */
    .stSuccess {
        background: linear-gradient(135deg, #d4fc79 0%, #96e6a1 100%) !important;
        color: #22543d !important;
        border: 2px solid #38ef7d !important;
        border-radius: 8px !important;
        padding: 12px !important;
        font-weight: 600 !important;
    }

    .stError {
        background: linear-gradient(135deg, #ffeaa7 0%, #fdcb6e 100%) !important;
        color: #d63031 !important;
        border: 2px solid #fd79a8 !important;
        border-radius: 8px !important;
        padding: 12px !important;
        font-weight: 600 !important;
    }

    /* Info message styling */
    .stInfo {
        background: linear-gradient(135deg, #a8edea 0%, #74ebd5 100%) !important;
        color: #0c4a6e !important;
        border: 2px solid #4facfe !important;
        border-radius: 8px !important;
        padding: 12px !important;
        font-weight: 600 !important;
    }

    /* Download button styling */
    .stDownloadButton>button {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 14px 32px !important;
        font-weight: 700 !important;
        font-size: 1.1em !important;
        box-shadow: 0 6px 20px rgba(245, 87, 108, 0.4) !important;
        transition: all 0.3s ease !important;
    }

    .stDownloadButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(245, 87, 108, 0.6) !important;
    }

    /* Main title styling with solid bright color */
    .main-title {
        color: #5b21b6 !important;
        text-align: center;
        margin-bottom: 15px;
        font-weight: 900;
        text-shadow: 2px 2px 4px rgba(91, 33, 182, 0.1);
    }

    .main-subtitle {
        color: #1e293b !important;
        text-align: center;
        margin-bottom: 35px;
        font-size: 1.2em;
        font-weight: 600;
    }

    /* Upload and tone selector container */
    .selector-container {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
        padding: 24px;
        border-radius: 16px;
        margin-bottom: 25px;
        box-shadow: 0 8px 24px rgba(102, 126, 234, 0.15);
        border: 2px solid #e6e9ff;
    }
    </style>
""", unsafe_allow_html=True)

# Main title with improved styling
st.markdown("<h1 class='main-title'>AI-Powered Report Summarizer & Insight Generator</h1>", unsafe_allow_html=True)
st.markdown("<p class='main-subtitle'>Upload a document to generate a professional summary, key findings, insights, and recommendations</p>", unsafe_allow_html=True)

# Create a container for upload and tone selector
st.markdown("<div class='selector-container'>", unsafe_allow_html=True)

# File uploader and tone selector in columns with improved layout
upload_col, tone_col = st.columns([0.7, 0.3])
with upload_col:
    uploaded_file = st.file_uploader(
        "Upload PDF or DOCX",
        type=["pdf", "docx"],
        key="file_uploader",
        help="Upload your document to generate a comprehensive report"
    )
with tone_col:
    st.markdown("<div style='margin-bottom: 5px; font-weight: 700; color: #2d3748; font-size: 1.1em;'>Report Tone:</div>", unsafe_allow_html=True)
    tone = st.selectbox(
        "",
        ["formal", "concise", "analytical"],
        key="tone_select",
        index=["formal", "concise", "analytical"].index(st.session_state.get('current_tone', 'formal'))
        if st.session_state.get('current_tone') in ["formal", "concise", "analytical"] else 0,
        help="Select the tone for your report generation"
    )

st.markdown("</div>", unsafe_allow_html=True)

# Initialize session state for storing extracted text and results
if 'extracted_text' not in st.session_state:
    st.session_state.extracted_text = None
if 'report_result' not in st.session_state:
    st.session_state.report_result = None
if 'file_uploaded' not in st.session_state:
    st.session_state.file_uploaded = False
if 'last_tone' not in st.session_state:
    st.session_state.last_tone = None
if 'current_tone' not in st.session_state:
    st.session_state.current_tone = "formal"

# Update current tone in session state
st.session_state.current_tone = tone

# Process file upload
if uploaded_file and not st.session_state.file_uploaded:
    try:
        with st.spinner("Extracting text from document..."):
            st.session_state.extracted_text = extract_text(uploaded_file.read(), uploaded_file.name)
            st.session_state.file_uploaded = True
            st.session_state.last_tone = None  # Reset to force regeneration
            st.success("✅ Text extracted successfully!")
    except Exception as e:
        st.error(f"❌ Error extracting text: {e}")

# Generate report when text is available and tone changes
if st.session_state.extracted_text and (st.session_state.report_result is None or st.session_state.last_tone != tone):
    try:
        with st.spinner(f"🤖 Generating report with {tone} tone..."):
            st.session_state.report_result = generate_summary_and_insights(st.session_state.extracted_text, tone)
            st.session_state.last_tone = tone
            st.success(f"✅ Report generated successfully with {tone} tone!")
    except Exception as e:
        st.error(f"❌ Error generating report: {e}")
        st.session_state.report_result = None

# Display tone indicator
if st.session_state.report_result:
    tone_indicator = f"""
    <span class="tone-indicator tone-{st.session_state.current_tone}">
        {st.session_state.current_tone.upper()} TONE
    </span>
    """
    st.markdown(f"""
    <div style='margin-bottom: 30px; display: flex; align-items: center; justify-content: center;'>
        <div style='font-weight: 700; color: #2d3748; margin-right: 12px; font-size: 1.2em;'>Current Tone:</div>
        {tone_indicator}
    </div>
    """, unsafe_allow_html=True)

# Display results if available
if st.session_state.report_result:
    result = st.session_state.report_result

    # Executive Summary Section
    st.markdown('<div class="report-container">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Executive Summary</div>', unsafe_allow_html=True)

    if result.get("Executive Summary"):
        st.markdown(f'<div class="content-paragraph">{result.get("Executive Summary", "")}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="empty-section">No executive summary generated.</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Key Findings Section
    st.markdown('<div class="report-container">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Key Findings</div>', unsafe_allow_html=True)

    findings_text = result.get("Key Findings", "")
    if findings_text:
        findings = [f.strip() for f in findings_text.split('\n\n') if f.strip()]
        if findings:
            for i, finding in enumerate(findings, 1):
                st.markdown(f'<div class="item-container">', unsafe_allow_html=True)
                st.markdown(f'<div class="item-title">Key Finding {i}</div>', unsafe_allow_html=True)

                # Split finding into lines
                lines = [line.strip() for line in finding.split('\n') if line.strip()]
                for line in lines:
                    st.markdown(f'<div class="item-content">• {line}</div>', unsafe_allow_html=True)

                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="empty-section">No key findings generated.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="empty-section">No key findings generated.</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Insights Section
    st.markdown('<div class="report-container">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Insights</div>', unsafe_allow_html=True)

    insights_text = result.get("Insights", "")
    if insights_text and insights_text.strip():
        # Try different splitting methods to handle various formats
        insights = []
        if '\n\n' in insights_text:
            insights = [i.strip() for i in insights_text.split('\n\n') if i.strip()]
        elif '\n• ' in insights_text:
            insights = [i.strip() for i in insights_text.split('\n• ') if i.strip()]
        elif '\n- ' in insights_text:
            insights = [i.strip() for i in insights_text.split('\n- ') if i.strip()]
        else:
            insights = [i.strip() for i in insights_text.split('\n') if i.strip()]

        if insights:
            for i, insight in enumerate(insights, 1):
                st.markdown(f'<div class="insight-item">', unsafe_allow_html=True)
                st.markdown(f'<div class="insight-title">Insight {i}</div>', unsafe_allow_html=True)

                # Handle different insight formats
                if '\n' in insight:
                    # Multi-line insight with structure
                    lines = [line.strip() for line in insight.split('\n') if line.strip()]
                    for line in lines:
                        st.markdown(f'<div class="insight-detail">• {line}</div>', unsafe_allow_html=True)
                else:
                    # Single line insight
                    st.markdown(f'<div class="insight-detail">• {insight}</div>', unsafe_allow_html=True)

                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="empty-section">No insights generated.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="empty-section">No insights generated.</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Recommendations Section
    st.markdown('<div class="report-container">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Recommendations</div>', unsafe_allow_html=True)

    recommendations = result.get("Recommendations", [])
    if recommendations:
        for idx, r in enumerate(recommendations, start=1):
            st.markdown(f"""
                <div class="recommendation">
                    <div class="rec-title">Recommendation {idx}: {r.get("recommendation", "N/A")}</div>
                    <div class="rec-detail"><strong>Owner:</strong> {r.get("owner", "N/A")}</div>
                    <div class="rec-detail"><strong>90-Day Milestone:</strong> {r.get("90d_milestone", "N/A")}</div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown('<div class="empty-section">No recommendations generated.</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Download Button
    if st.session_state.report_result:
        docx_data = export_to_docx(result)
        st.download_button(
            label="📥 Download Full Report (DOCX)",
            data=docx_data,
            file_name=f"AI_Report_Summary_{tone}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
else:
    st.info("Please upload a file to generate a report.")