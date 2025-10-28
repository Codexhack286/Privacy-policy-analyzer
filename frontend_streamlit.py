import streamlit as st
import requests

# UI styling
st.set_page_config(page_title="Policy Classifier", page_icon="🔐", layout="centered")
st.markdown(
    """
    <style>
        .main {background-color: #f6f8fa;}
        .stTextArea textarea {
            background-color: #eaf1fb; 
            font-size: 1.1em;
            color: #000000;
            border: 1px solid #ccc;
        }
        .stButton button {background-color: #0057b7; color: white; font-weight: bold;}
    </style>
    """, unsafe_allow_html=True)

st.title("🔐 Privacy Policy Clause Classifier")
st.subheader("Analyze and classify ToS / Privacy Policy content using AI")

text_input = st.text_area(
    "Paste a section of Terms of Service or Privacy Policy here:",
    height=170,
    help="Works best on clear paragraphs or sections. Long documents will work, but may take longer to classify."
)

THRESHOLD_DISPLAY = 0.5
LABELS = [
    "First Party Collection/Use", "Third Party Sharing/Collection", "User Choice/Control", 
    "User Access, Edit & Deletion", "Data Retention", "Data Security", "Policy Change", 
    "Do Not Track", "International & Specific Audiences", "Miscellaneous and Other", "Contact Information", 
    "User Choices/Consent Mechanisms"
]

if st.button("🔎 Classify Section"):
    if len(text_input.strip()) < 12:
        st.warning("Please enter a substantial policy or ToS section.")
    else:
        try:
            # Change this URL if running FastAPI somewhere else
            response = requests.post(
                "http://localhost:8000/predict", json={"text": text_input}
            )
            result = response.json()
            st.markdown("### 🧾 Prediction Results")
            positive_labels = [
                (lbl, score) for lbl, score in zip(LABELS, result["scores"]) 
                if score > THRESHOLD_DISPLAY
            ]
            if positive_labels:
                st.success("**The following privacy categories were detected:**")
                st.table(
                    {
                        "Category": [x[0] for x in positive_labels],
                        "Confidence": [f"{x[1]*100:.1f}%" for x in positive_labels]
                    }
                )
            else:
                st.info("No categories detected above the threshold.")
            
            # Show all confidence scores as a chart
            st.markdown("#### Category Confidence Overview")
            st.bar_chart(
                {lbl: score for lbl, score in zip(LABELS, result["scores"])}
            )
            st.caption("Model: Hacktrix-121/bert-base-uncased-opp115-multilabel")
        except Exception as e:
            st.error(f"Error connecting to backend: {str(e)}")

st.markdown("---")
st.caption("Powered by Streamlit & FastAPI • Hugging Face Transformers")
