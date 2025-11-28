"""
app.py
Main Streamlit application file for the Book Passage Analyzer.
Handles the user interface, file uploads, and displays analysis results.
"""

import streamlit as st
from file_loader import load_file
from text_analysis import count_words, detect_emotion, extract_themes, summarize_passage, identify_book
from utils import clean_text

def main():
    """
    Main function to run the Streamlit application.
    Sets up the page layout, handles inputs, and triggers analysis.
    """
    st.set_page_config(
        page_title="Book Passage Analyzer",
        layout="wide"
    )
    
    st.title("Book Passage Analyzer")
    st.markdown("""
    Upload a PDF or TXT file containing a book passage, and this tool will:
    - Count the total words
    - Detect the predominant emotion
    - Identify possible books (based on keywords)
    - Extract key themes and topics
    - Generate a brief summary
    """)
    
    st.divider()
    
    st.subheader("Input Your Passage")
    tab1, tab2 = st.tabs(["Upload File", "Paste Text"])
    
    text_to_analyze = None
    
    # Tab 1: File Upload
    with tab1:
        uploaded_file = st.file_uploader(
            "Choose a PDF or TXT file",
            type=['pdf', 'txt']
        )
        
        if uploaded_file is not None:
            st.success(f"File uploaded: {uploaded_file.name}")
            
            if st.button("Analyze File", type="primary", key="analyze_file"):
                with st.spinner("Extracting text from file..."):
                    extracted_text = load_file(uploaded_file)
                
                if extracted_text.startswith("Error") or extracted_text.startswith("Unsupported"):
                    st.error(extracted_text)
                else:
                    text_to_analyze = clean_text(extracted_text)
        else:
            st.info("Upload a PDF or TXT file to begin analysis.")
    
    # Tab 2: Direct Text Input
    with tab2:
        user_text = st.text_area(
            "Paste your passage here:",
            height=250,
            placeholder="Enter or paste the book passage you want to analyze..."
        )
        
        if user_text.strip():
            st.success(f"Text entered ({len(user_text.split())} words)")
            
            if st.button("Analyze Text", type="primary", key="analyze_text"):
                text_to_analyze = clean_text(user_text)
        else:
            st.info("Paste some text above to begin analysis.")
    
    # Perform analysis if text is available
    if text_to_analyze:
        if not text_to_analyze:
            st.warning("No valid text could be extracted.")
        else:
            # Display the input text in an expandable section
            with st.expander("View Input Text"):
                st.text_area(
                    "Content",
                    text_to_analyze,
                    height=200,
                    disabled=True,
                    key="view_text"
                )
            
            st.divider()
            
            st.subheader("Analysis Results")
            
            # Run analysis functions
            with st.spinner("Analyzing text..."):
                word_count = count_words(text_to_analyze)
                emotion = detect_emotion(text_to_analyze)
                themes = extract_themes(text_to_analyze)
                summary = summarize_passage(text_to_analyze)
                book_info = identify_book(text_to_analyze)
            
            # Display metrics in columns
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric(
                    label="Total Word Count",
                    value=f"{word_count:,}"
                )
                
                st.metric(
                    label="Predominant Emotion",
                    value=emotion
                )
                
                st.markdown("---")
                st.markdown("**Possible Book Source(s):**")
                st.info(book_info)
            
            with col2:
                st.markdown("**Dominant Themes:**")
                for i, theme in enumerate(themes, 1):
                    st.markdown(f"{i}. {theme}")
            
            st.divider()
            
            # Display Summary
            st.subheader("Summary")
            st.info(summary)
            
            st.divider()
            
            st.success("Analysis complete!")
    
    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: gray;'>
        Book Passage Analyzer v3.0
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
