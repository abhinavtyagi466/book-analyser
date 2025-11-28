import re
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import nltk
from collections import Counter
import math
from duckduckgo_search import DDGS

def count_words(text):
    """
    Counts the total number of words in the text using regex.
    
    Args:
        text (str): The input text to analyze.
        
    Returns:
        int: The count of words found.
    """
    if not text:
        return 0
    # Find all word boundaries to ensure accurate counting
    words = re.findall(r'\b\w+\b', text)
    return len(words)

def detect_emotion(text):
    """
    Detects the predominant emotion in the text using a hybrid approach of 
    keyword mapping and VADER sentiment analysis.
    
    Args:
        text (str): The input text to analyze.
        
    Returns:
        str: The detected emotion category.
    """
    if not text:
        return "neutral"
    
    text_lower = text.lower()
    
    # Dictionary mapping complex emotions to related keywords
    emotion_keywords = {
        "fear / despair": [
            "fear", "afraid", "terror", "despair", "hopeless", "dread",
            "panic", "horror", "nightmare", "anguish", "torment", "agony",
            "suffering", "doomed", "condemned", "death", "dying", "killed"
        ],
        "helplessness / powerless": [
            "helpless", "powerless", "victim", "trapped", "prisoner", "captive",
            "forced", "coerced", "controlled", "dominated", "oppressed",
            "subjugated", "enslaved", "imprisoned", "confined", "bound"
        ],
        "moral conflict / ethical struggle": [
            "conscience", "moral", "ethics", "right", "wrong", "guilt",
            "shame", "dilemma", "conflict", "struggle", "choice", "decision",
            "humanity", "dignity", "honor", "principle", "values"
        ],
        "grief / sadness": [
            "grief", "sad", "sorrow", "mourning", "loss", "tears",
            "crying", "weeping", "heartbreak", "melancholy", "depressed",
            "misery", "lonely", "alone", "abandoned"
        ],
        "joy / hopeful": [
            "joy", "happy", "hope", "optimism", "love", "peace",
            "freedom", "liberation", "triumph", "victory", "success",
            "celebration", "delight", "pleasure", "wonderful"
        ],
        "reflective / contemplative": [
            "meaning", "purpose", "existence", "philosophy", "thought",
            "reflection", "contemplation", "meditation", "understanding",
            "wisdom", "insight", "introspection", "realization"
        ]
    }
    
    # Calculate scores for each emotion category based on keyword frequency
    emotion_scores = {}
    for emotion, keywords in emotion_keywords.items():
        score = sum(text_lower.count(keyword) for keyword in keywords)
        emotion_scores[emotion] = score
    
    # Use VADER for sentiment intensity validation
    analyzer = SentimentIntensityAnalyzer()
    sentiment = analyzer.polarity_scores(text)
    compound = sentiment['compound']
    
    # Find the emotion with the highest keyword score
    max_emotion = max(emotion_scores.items(), key=lambda x: x[1])
    
    # Logic to determine the final emotion
    if max_emotion[1] >= 3:
        dominant_emotion = max_emotion[0]
        # Check for mixed emotions (e.g., fear + helplessness)
        top_emotions = sorted(emotion_scores.items(), key=lambda x: x[1], reverse=True)
        if len(top_emotions) >= 2 and top_emotions[1][1] >= 2:
            return f"{top_emotions[0][0]} + {top_emotions[1][0]}"
        else:
            return dominant_emotion
    
    # Fallback to VADER sentiment if keyword scores are low
    elif compound >= 0.5:
        return "joy / hopeful"
    elif compound <= -0.5:
        if emotion_scores.get("fear / despair", 0) > emotion_scores.get("grief / sadness", 0):
            return "fear / despair"
        else:
            return "grief / sadness"
    elif abs(compound) < 0.1:
        return "neutral"
    else:
        if emotion_scores.get("reflective / contemplative", 0) > 0:
            return "reflective / contemplative"
        elif compound > 0:
            return "joy / hopeful"
        else:
            return "sad / negative"

def identify_book(text):
    """
    Identifies possible books based on specific keywords found in the text.
    Uses a local database of keywords for known books.
    
    Args:
        text (str): The input text to analyze.
        
    Returns:
        str: The identified book title or a message indicating no match found.
    """
    if not text:
        return "No text provided for analysis."
    
    text_lower = text.lower()
    
    # Database of books and their specific keywords
    # Focused on the examples provided in the assignment
    book_database = {
        "Man's Search for Meaning — Viktor Frankl": [
            "frankl", "logotherapy", "concentration camp", "auschwitz", "prisoner", 
            "capos", "meaning to life", "existential", "gas chambers", "crematorium",
            "selection process", "ss men", "transport"
        ],
        "The Alchemist — Paulo Coelho": [
            "santiago", "personal legend", "crystal merchant", "pyramids", "alchemist", 
            "fatima", "sheep", "shepherd", "andalusia", "treasure", "dream", "omen",
            "king of salem", "melchizedek"
        ],
        "To Kill a Mockingbird — Harper Lee": [
            "atticus", "scout", "jem", "boo radley", "maycomb", "mockingbird", 
            "finch", "tom robinson", "courtroom", "lawyer", "calpurnia", "radley place"
        ],
        "1984 — George Orwell": [
            "winston", "big brother", "ingsoc", "newspeak", "doublethink", 
            "telescreen", "julia", "o'brien", "ministry of truth", "thought police"
        ],
        "The Great Gatsby — F. Scott Fitzgerald": [
            "gatsby", "daisy", "nick carraway", "west egg", "green light", 
            "tom buchanan", "jordan baker", "party", "plaza", "roaring twenties"
        ]
    }
    
    matches = []
    for book, keywords in book_database.items():
        # Count how many unique keywords appear in the text
        score = sum(1 for k in keywords if k in text_lower)
        
        # Threshold: At least 2 unique keywords must match to suggest a book
        if score >= 2:
            matches.append((book, score))
    
    if matches:
        # Sort by score (highest matches first)
        matches.sort(key=lambda x: x[1], reverse=True)
        
        # Return top 3 matches if available, or just the top one
        top_books = [match[0] for match in matches[:3]]
        return "\n".join([f"• {book}" for book in top_books])
    
    return "Could not identify the book from the provided text based on local database."

def extract_themes(text):
    """
    Extracts dominant themes from the text using NLP techniques including
    noun phrase extraction and frequency analysis.
    
    Args:
        text (str): The input text.
        
    Returns:
        list: A list of identified themes.
    """
    if not text:
        return []
    
    # Ensure NLTK data is available
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt', quiet=True)
    
    text_lower = text.lower()
    
    # Extract noun phrases to identify key concepts
    blob = TextBlob(text)
    noun_phrases = blob.noun_phrases
    
    noun_phrase_freq = Counter([str(np).lower() for np in noun_phrases])
    
    # Predefined theme categories with associated keywords
    theme_patterns = {
        "survival & endurance": ["survive", "survival", "endure", "persist", "live", "living", "existence"],
        "suffering & hardship": ["suffer", "pain", "agony", "hardship", "torment", "misery", "struggle"],
        "freedom & liberation": ["freedom", "free", "liberation", "escape", "release", "liberty"],
        "death & mortality": ["death", "die", "dying", "dead", "kill", "murder", "crematorium"],
        "hope & resilience": ["hope", "hope", "strength", "courage", "spirit", "will"],
        "oppression & control": ["oppression", "control", "domination", "force", "command", "power"],
        "humanity & dignity": ["human", "humanity", "dignity", "honor", "respect", "worth"],
        "choice & decision": ["choice", "choose", "decision", "decide", "option", "alternative"],
        "meaning & purpose": ["meaning", "purpose", "reason", "why", "significance", "value"],
        "fear & terror": ["fear", "afraid", "terror", "scared", "dread", "panic"],
        "loss & grief": ["loss", "lose", "grief", "mourn", "sorrow", "sadness"],
        "imprisonment & captivity": ["prison", "prisoner", "captive", "confined", "trapped", "jail"],
        "war & conflict": ["war", "battle", "fight", "conflict", "combat", "struggle"],
        "memory & reflection": ["remember", "memory", "recall", "reflect", "thought", "think"],
        "community & solidarity": ["together", "community", "group", "collective", "united", "solidarity"]
    }
    
    # Score themes based on keyword occurrences
    theme_scores = {}
    for theme, keywords in theme_patterns.items():
        score = sum(text_lower.count(keyword) for keyword in keywords)
        if score > 0:
            theme_scores[theme] = score
    
    # Extract frequent meaningful words
    words = re.findall(r'\b[a-z]{4,}\b', text_lower)
    
    stopwords = {
        "that", "this", "with", "from", "have", "were", "been", "will",
        "would", "could", "should", "their", "there", "where", "which",
        "about", "other", "some", "than", "into", "them", "these", "those",
        "what", "when", "your", "more", "very", "much", "many", "such"
    }
    
    meaningful_words = [w for w in words if w not in stopwords]
    word_freq = Counter(meaningful_words)
    
    top_words = [word for word, count in word_freq.most_common(15) if count >= 3]
    
    themes = []
    
    # Prioritize themes with high scores
    sorted_themes = sorted(theme_scores.items(), key=lambda x: x[1], reverse=True)
    for theme, score in sorted_themes:
        if score >= 3 and len(themes) < 3:
            themes.append(theme.title())
    
    # Add important noun phrases
    if noun_phrases:
        top_noun_phrases = [phrase for phrase, count in noun_phrase_freq.most_common(8) if count >= 2]
        for phrase in top_noun_phrases:
            if len(themes) < 5 and phrase not in [t.lower() for t in themes]:
                themes.append(phrase.title())
    
    # Add frequent words if needed
    for word in top_words:
        if len(themes) < 5 and word not in [t.lower() for t in themes]:
            themes.append(word.title())
    
    return themes[:5] if themes else ["Text too short or generic to extract themes"]

def summarize_passage(text, num_sentences=3):
    """
    Generates an extractive summary of the passage by ranking sentences based on
    information density (word frequency).
    
    Args:
        text (str): The input text.
        num_sentences (int): Number of sentences to include in the summary.
        
    Returns:
        str: The generated summary.
    """
    if not text:
        return ""
    
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt', quiet=True)
    
    from utils import clean_text, extract_sentences
    
    cleaned = clean_text(text)
    
    # Tokenize text into sentences
    sentences = nltk.sent_tokenize(cleaned)
    
    # Filter out very short sentences
    sentences = [s for s in sentences if len(s.split()) >= 5]
    
    if len(sentences) == 0:
        return "Unable to generate summary."
    
    if len(sentences) <= 3:
        return " ".join(sentences)
    
    # Tokenize words for frequency analysis
    words = nltk.word_tokenize(cleaned.lower())
    words = [w for w in words if re.match(r"[a-zA-Z]+", w)]
    
    stopwords = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "as", "by", "is", "was", "are", "were", "be", "been",
        "that", "this", "these", "those", "it", "its", "they", "them", "their",
        "from", "have", "has", "had", "will", "would", "could", "should",
        "may", "might", "can", "must", "do", "does", "did", "not", "no",
        "about", "into", "through", "during", "before", "after", "above",
        "below", "up", "down", "out", "over", "under", "again", "further",
        "then", "once", "here", "there", "when", "where", "why", "how",
        "all", "both", "each", "few", "more", "most", "other", "some", "such",
        "only", "own", "same", "so", "than", "too", "very", "just", "what",
        "which", "who", "whom", "whose", "if", "because", "while", "also"
    }
    
    meaningful_words = [w for w in words if w not in stopwords and len(w) >= 4]
    
    word_freq = Counter(meaningful_words)
    
    sentence_scores = {}
    
    # Score sentences based on the frequency of meaningful words they contain
    for sentence in sentences:
        sent_words = nltk.word_tokenize(sentence.lower())
        sent_words = [w for w in sent_words if re.match(r"[a-zA-Z]+", w)]
        
        score = sum(word_freq.get(word, 0) for word in sent_words)
        
        # Normalize score by sentence length to avoid bias towards long sentences
        if len(sent_words) > 0:
            score = score / len(sent_words)
        
        sentence_scores[sentence] = score
    
    # Select top N sentences
    best_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
    selected = [sent for sent, score in best_sentences[:num_sentences]]
    
    # Reorder selected sentences to match original flow
    selected_ordered = [s for s in sentences if s in selected]
    
    return " ".join(selected_ordered)
