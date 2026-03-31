import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import time
import json

st.set_page_config(page_title="Editorial AI - Research & Script Pipeline", page_icon="🎙️", layout="wide")

# --- MOCK DATA ---
random.seed(42)

SAMPLE_DOCUMENTS = [
    {"name": "UK_Competition_Law_Reform_2026.pdf", "pages": 142, "size": "4.2 MB", "type": "Government White Paper"},
    {"name": "FCA_Crypto_Regulation_Framework.pdf", "pages": 87, "size": "2.8 MB", "type": "Regulatory Document"},
    {"name": "AI_Liability_EU_Directive_Draft.pdf", "pages": 63, "size": "1.9 MB", "type": "EU Directive"},
    {"name": "Class_Action_Trends_Q1_2026.pdf", "pages": 34, "size": "1.1 MB", "type": "Industry Report"},
    {"name": "Data_Privacy_Enforcement_Actions.pdf", "pages": 28, "size": "890 KB", "type": "Case Compilation"},
]

SAMPLE_RSS_FEEDS = [
    {"name": "Law360 UK", "url": "law360.co.uk/rss", "articles_today": 14, "relevant": 4},
    {"name": "Legal Futures", "url": "legalfutures.co.uk/feed", "articles_today": 8, "relevant": 2},
    {"name": "The Lawyer", "url": "thelawyer.com/feed", "articles_today": 11, "relevant": 3},
    {"name": "Litigation Futures", "url": "litigationfutures.com/feed", "articles_today": 6, "relevant": 2},
    {"name": "BAILII Recent Judgments", "url": "bailii.org/recent.rss", "articles_today": 22, "relevant": 5},
]

SERIES_PLAN = {
    "title": "The AI Liability Puzzle: Who Pays When Algorithms Go Wrong?",
    "episodes": [
        {
            "ep": 1,
            "title": "The Liability Gap",
            "angle": "Current legal frameworks were not designed for autonomous AI decisions. We explore the gap between existing product liability law and the reality of AI systems that learn and adapt.",
            "sources": ["AI_Liability_EU_Directive_Draft.pdf (pp. 12-28)", "Law360: 'AI Liability Framework Takes Shape' (Mar 28)"],
            "duration": "18-22 min",
            "confidence": 0.94
        },
        {
            "ep": 2,
            "title": "The EU's Answer",
            "angle": "Deep dive into the EU AI Liability Directive. What it covers, what it misses, and why the 'presumption of causality' is the most debated clause in Brussels right now.",
            "sources": ["AI_Liability_EU_Directive_Draft.pdf (pp. 29-47)", "FCA_Crypto_Regulation_Framework.pdf (analogies, pp. 8-15)"],
            "duration": "20-25 min",
            "confidence": 0.91
        },
        {
            "ep": 3,
            "title": "The UK's Different Path",
            "angle": "The UK chose not to follow the EU model. We examine the Law Commission's alternative approach and what it means for AI companies based in London.",
            "sources": ["UK_Competition_Law_Reform_2026.pdf (pp. 67-89)", "Legal Futures: 'UK Charts Own Course on AI' (Mar 25)"],
            "duration": "16-20 min",
            "confidence": 0.87
        },
        {
            "ep": 4,
            "title": "The First Cases",
            "angle": "Real lawsuits are starting to land. From healthcare misdiagnosis to hiring discrimination, we look at the early case law that will shape everything that follows.",
            "sources": ["Class_Action_Trends_Q1_2026.pdf", "BAILII: 3 recent AI-related judgments"],
            "duration": "22-26 min",
            "confidence": 0.82
        },
    ]
}

SAMPLE_SCRIPT = """INTRO
[MUSIC: Ambient electronic, builds slowly]

HOST: Welcome to The Brief -- your weekly deep dive into the legal stories shaping tomorrow. I'm [Host Name], and this week we are tackling something that every technology company, every insurer, and every in-house lawyer needs to understand: who is liable when an AI system causes harm?

[MUSIC: Fades]

HOST: Let me start with a number. According to a compilation of Q1 2026 class action filings, claims involving AI-driven decisions have increased 340% year-over-year. Three hundred and forty percent. And the legal frameworks we have? They were built for a world where products did not learn, did not adapt, and did not make autonomous decisions.

SEGMENT 1: THE LIABILITY GAP
[SOUND: Brief transition sting]

HOST: The core problem is straightforward. Traditional product liability law assumes a defect exists at the time of manufacture. You buy a toaster, it catches fire because of a faulty wire -- the manufacturer is liable. Clear chain of causation.

But AI breaks this model. A machine learning system might work perfectly at deployment and then develop problematic behaviors through continued learning. The "defect," if you can call it that, emerges after the product leaves the manufacturer's hands.

[QUOTE - from EU Directive, page 14]
"The complexity, autonomy, and opacity of AI systems make it excessively difficult for victims to identify the liable person and prove fault or defectiveness."

HOST: That quote is from the EU AI Liability Directive draft, and it captures the fundamental challenge. We are dealing with systems where even the developers cannot always explain why a specific decision was made. So how do you prove fault?

CONFIDENCE NOTE: The 340% increase figure comes from the Class Action Trends Q1 2026 report (page 7, Table 2). Cross-referenced with BAILII filings database. Confidence: HIGH (0.94). The EU Directive quote is verbatim from the source document, page 14, paragraph 3.

[SEGMENT CONTINUES...]"""

DAILY_BRIEFING = {
    "date": "March 31, 2026",
    "stories": [
        {
            "headline": "FCA Issues Final Guidance on Crypto Asset Promotions",
            "source": "Law360 UK",
            "summary": "The Financial Conduct Authority published its finalized rules for crypto marketing, closing a consultation period that drew over 200 responses. Key change: social media influencers now face personal liability for misleading promotions.",
            "relevance": "High",
            "confidence": 0.96,
            "angle": "The personal liability angle for influencers is the hook. Compare with traditional financial promotion rules -- this is unprecedented."
        },
        {
            "headline": "Supreme Court to Hear Landmark AI Patent Case",
            "source": "Legal Futures",
            "summary": "The Supreme Court has granted leave to appeal in Thaler v Comptroller-General, the long-running case over whether an AI system can be named as an inventor on a patent application.",
            "relevance": "High",
            "confidence": 0.93,
            "angle": "This has been bouncing around courts globally. UK Supreme Court ruling could set the template for other jurisdictions."
        },
        {
            "headline": "Major Law Firms Report 15% Drop in Trainee Retention",
            "source": "The Lawyer",
            "summary": "A survey of 50 UK law firms found that trainee solicitor retention rates fell to their lowest level in a decade, with firms citing competition from legal tech companies and in-house roles.",
            "relevance": "Medium",
            "confidence": 0.88,
            "angle": "The legal tech talent drain angle. Interesting for audience but not core legal analysis."
        },
        {
            "headline": "New Data Privacy Enforcement Action Against Health Tech Startup",
            "source": "Litigation Futures",
            "summary": "The ICO has issued a preliminary enforcement notice against MediScan AI for processing patient data without adequate consent mechanisms. Fine could reach GBP 4.2M.",
            "relevance": "High",
            "confidence": 0.91,
            "angle": "Ties into the AI liability series. Real-world enforcement shows regulators are getting serious."
        },
    ]
}

# --- SIDEBAR ---
st.sidebar.markdown("### 🎙️ Editorial AI")
st.sidebar.caption("Research & Script Pipeline for Audio Production")
st.sidebar.divider()
page = st.sidebar.radio("Navigation", [
    "Document Ingestion", "Series Planner", "Daily Briefing", "Script Generator", "Pipeline Stats"
], label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.metric("Documents Loaded", len(SAMPLE_DOCUMENTS))
st.sidebar.metric("RSS Feeds Active", len(SAMPLE_RSS_FEEDS))
st.sidebar.metric("Scripts Generated", "47 this month")

# --- DOCUMENT INGESTION ---
if page == "Document Ingestion":
    st.title("Document Ingestion")
    st.caption("Upload PDFs, research papers, and regulatory documents for AI analysis")

    tab1, tab2 = st.tabs(["Document Library", "RSS Feed Monitor"])

    with tab1:
        st.subheader("Loaded Documents")

        uploaded = st.file_uploader("Upload new documents (PDF)", type=["pdf"], accept_multiple_files=True)
        if uploaded:
            st.success(f"Uploaded {len(uploaded)} document(s) -- processing with Claude API...")

        for doc in SAMPLE_DOCUMENTS:
            with st.container(border=True):
                c1, c2, c3, c4 = st.columns([3, 1, 1, 1])
                c1.markdown(f"**{doc['name']}**")
                c1.caption(doc["type"])
                c2.metric("Pages", doc["pages"])
                c3.metric("Size", doc["size"])
                c4.markdown("🟢 Processed")

        st.divider()
        st.subheader("Processing Pipeline")
        st.markdown("""
        1. **PDF Text Extraction** -- PyPDF2/pdfplumber extracts text, preserving structure
        2. **Chunking** -- Documents split into overlapping 2,000-token chunks with metadata
        3. **Claude Analysis** -- Each chunk analyzed for key claims, entities, and legal principles
        4. **Cross-Reference** -- Claims linked to source pages with confidence scores
        5. **Index** -- Searchable index built for script generation queries
        """)

    with tab2:
        st.subheader("RSS Feed Monitor")
        st.caption("Automated monitoring of legal news sources")

        total_articles = sum(f["articles_today"] for f in SAMPLE_RSS_FEEDS)
        total_relevant = sum(f["relevant"] for f in SAMPLE_RSS_FEEDS)

        c1, c2, c3 = st.columns(3)
        c1.metric("Feeds Monitored", len(SAMPLE_RSS_FEEDS))
        c2.metric("Articles Today", total_articles)
        c3.metric("Editorially Relevant", total_relevant, help="Filtered by keyword matching + AI relevance scoring")

        st.divider()
        for feed in SAMPLE_RSS_FEEDS:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 1, 1])
                c1.markdown(f"**{feed['name']}**")
                c1.caption(feed["url"])
                c2.metric("Articles", feed["articles_today"])
                c3.metric("Relevant", feed["relevant"])

# --- SERIES PLANNER ---
elif page == "Series Planner":
    st.title("Series Planner")
    st.caption("AI-generated multi-episode series plans from document corpus")

    st.subheader(f"Proposed Series: \"{SERIES_PLAN['title']}\"")
    st.caption("Generated from 5 source documents | 4 episodes | Est. 76-93 min total runtime")

    for ep in SERIES_PLAN["episodes"]:
        with st.expander(f"Episode {ep['ep']}: **{ep['title']}** ({ep['duration']})", expanded=(ep['ep'] == 1)):
            st.markdown(f"**Editorial Angle:** {ep['angle']}")
            st.markdown("**Sources:**")
            for src in ep["sources"]:
                st.markdown(f"- {src}")

            conf_color = "#66cc66" if ep["confidence"] >= 0.9 else "#ffa64d" if ep["confidence"] >= 0.8 else "#ff6666"
            st.markdown(f"**Source Confidence:** <span style='color:{conf_color}'>{ep['confidence']:.0%}</span>", unsafe_allow_html=True)
            st.progress(ep["confidence"])

    st.divider()
    st.info("Series plans are generated by analyzing the full document corpus with Claude, identifying narrative threads that connect across sources, and proposing episode structures with editorial angles.")

# --- DAILY BRIEFING ---
elif page == "Daily Briefing":
    st.title(f"Daily Briefing -- {DAILY_BRIEFING['date']}")
    st.caption("AI-curated news digest from RSS feeds, ready for broadcast")

    for i, story in enumerate(DAILY_BRIEFING["stories"], 1):
        relevance_color = {"High": "🔴", "Medium": "🟡", "Low": "⚪"}.get(story["relevance"], "⚪")
        with st.container(border=True):
            st.markdown(f"### {relevance_color} {story['headline']}")
            st.caption(f"Source: {story['source']} | Relevance: {story['relevance']} | Confidence: {story['confidence']:.0%}")
            st.markdown(f"**Summary:** {story['summary']}")
            st.markdown(f"**Suggested Angle:** _{story['angle']}_")

    st.divider()
    st.subheader("Briefing Config")
    col1, col2 = st.columns(2)
    with col1:
        st.multiselect("Focus Topics", ["AI Regulation", "Financial Services", "Data Privacy", "Competition Law", "Employment Law", "IP/Patents"], default=["AI Regulation", "Data Privacy", "IP/Patents"])
    with col2:
        st.slider("Minimum Relevance Score", 0.0, 1.0, 0.7, 0.05)
        st.selectbox("Output Format", ["Broadcast Script", "Written Summary", "Bullet Points"])

# --- SCRIPT GENERATOR ---
elif page == "Script Generator":
    st.title("Script Generator")
    st.caption("Claude-powered broadcast-quality script generation with source citations")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("Generation Settings")
        mode = st.radio("Mode", ["Series Episode", "Daily Briefing Item", "Custom Topic"])
        if mode == "Series Episode":
            ep_choice = st.selectbox("Episode", [f"Ep {e['ep']}: {e['title']}" for e in SERIES_PLAN["episodes"]])
        elif mode == "Daily Briefing Item":
            story_choice = st.selectbox("Story", [s["headline"] for s in DAILY_BRIEFING["stories"]])
        else:
            st.text_area("Topic / Brief", placeholder="e.g., The implications of the Thaler v Comptroller-General ruling for AI inventorship...")

        target_duration = st.slider("Target Duration (min)", 5, 30, 18)
        tone = st.selectbox("Tone", ["Authoritative & Analytical", "Conversational & Accessible", "Investigative & Provocative"])
        include_quotes = st.checkbox("Include source quotes", value=True)
        include_confidence = st.checkbox("Include confidence annotations", value=True)
        generate_btn = st.button("Generate Script", type="primary", use_container_width=True)

    with col2:
        if generate_btn:
            with st.status("Generating broadcast script...", expanded=True) as status:
                st.write("Querying document index for relevant chunks...")
                time.sleep(0.5)
                st.write("Found 14 relevant passages across 3 documents")
                time.sleep(0.3)
                st.write("Generating script structure with Claude...")
                time.sleep(0.8)
                st.write("Adding source citations and confidence scores...")
                time.sleep(0.4)
                st.write("Formatting for broadcast...")
                time.sleep(0.3)
                status.update(label="Script generated!", state="complete")

            st.subheader("Generated Script")
            st.caption("Episode 1: The Liability Gap | ~18 min | 4 source citations")
            with st.container(border=True):
                st.code(SAMPLE_SCRIPT, language="markdown")

            st.subheader("Source Map")
            sources = [
                {"claim": "Claims involving AI-driven decisions increased 340% YoY", "source": "Class_Action_Trends_Q1_2026.pdf, p.7", "confidence": 0.94},
                {"claim": "EU AI Liability Directive quote on complexity and opacity", "source": "AI_Liability_EU_Directive_Draft.pdf, p.14", "confidence": 0.98},
                {"claim": "Existing product liability assumes defect at time of manufacture", "source": "UK_Competition_Law_Reform_2026.pdf, p.71", "confidence": 0.91},
                {"claim": "ML systems can develop problematic behaviors post-deployment", "source": "Multiple sources (cross-referenced)", "confidence": 0.89},
            ]
            st.dataframe(pd.DataFrame(sources), use_container_width=True, hide_index=True,
                        column_config={
                            "confidence": st.column_config.ProgressColumn("Confidence", min_value=0, max_value=1, format="%.0%%")
                        })
        else:
            st.info("Configure settings and click 'Generate Script' to produce a broadcast-ready script with source citations.")

# --- PIPELINE STATS ---
elif page == "Pipeline Stats":
    st.title("Pipeline Statistics")
    st.caption("Performance metrics for the editorial research pipeline")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Scripts Generated", "47", "+12 this week")
    c2.metric("Documents Processed", "234", "+18 this month")
    c3.metric("Avg Confidence Score", "91.2%", "+1.3%")
    c4.metric("Avg Generation Time", "8.4s", "-1.2s")

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Scripts by Topic Area")
        topic_data = pd.DataFrame({
            "Topic": ["AI Regulation", "Financial Services", "Data Privacy", "Competition Law", "Employment", "IP/Patents"],
            "Scripts": [14, 9, 8, 7, 5, 4]
        })
        fig = px.bar(topic_data, x="Topic", y="Scripts", color="Scripts", color_continuous_scale="Oranges")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                         font_color="#fafafa", height=350, margin=dict(t=20, b=20), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Confidence Score Distribution")
        conf_scores = [random.uniform(0.75, 0.99) for _ in range(47)]
        fig2 = px.histogram(x=conf_scores, nbins=20, labels={"x": "Confidence", "y": "Scripts"})
        fig2.update_traces(marker_color="#e07c3e")
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#fafafa", height=350, margin=dict(t=20, b=20))
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    st.subheader("Processing Pipeline Performance")
    pipeline_data = pd.DataFrame({
        "Stage": ["PDF Extraction", "Chunking", "Claude Analysis", "Cross-Reference", "Script Generation"],
        "Avg Time (s)": [1.2, 0.3, 4.8, 1.1, 8.4],
        "Success Rate": [99.8, 100.0, 98.5, 97.2, 99.1]
    })
    st.dataframe(pipeline_data, use_container_width=True, hide_index=True,
                column_config={
                    "Avg Time (s)": st.column_config.NumberColumn(format="%.1f s"),
                    "Success Rate": st.column_config.ProgressColumn("Success Rate", min_value=0, max_value=100, format="%.1f%%")
                })

# --- FOOTER ---
st.sidebar.divider()
st.sidebar.caption("Built by Marco Z. | AI Ops & Integration")
st.sidebar.caption("Demo for Editorial Research & Script Pipeline")
