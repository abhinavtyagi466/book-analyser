"""
utils.py
Helper functions for text processing and cleaning.
"""

import re

def clean_text(text):
    """
    Cleans the input text by removing extra whitespace and non-printable characters.
    
    Args:
        text (str): The raw input text.
        
    Returns:
        str: The cleaned text.
    """
    if not text:
        return ""
    
    # Replace multiple spaces/newlines with a single space
    text = re.sub(r'\s+', ' ', text)
    
    # Replace non-printable characters with a space to prevent word merging
    text = re.sub(r'[^\x20-\x7E\n]', ' ', text)
    
    return text.strip()

def extract_sentences(text):
    """
    Splits text into a list of sentences using regex.
    Note: For more advanced splitting, NLTK sent_tokenize is preferred in analysis modules.
    
    Args:
        text (str): The input text.
        
    Returns:
        list: A list of sentence strings.
    """
    # Split by common sentence terminators (. ! ?)
    sentences = re.split(r'[.!?]+', text)
    
    # Clean and filter empty strings
    sentences = [s.strip() for s in sentences if s.strip()]
    
    return sentences

def is_meaningful_sentence(sentence, min_words=5):
    """
    Checks if a sentence is meaningful based on word count.
    
    Args:
        sentence (str): The sentence to check.
        min_words (int): Minimum number of words required.
        
    Returns:
        bool: True if the sentence is meaningful, False otherwise.
    """
    words = re.findall(r'\b\w+\b', sentence)
    return len(words) >= min_words
