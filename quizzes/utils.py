import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load French models
nlp = spacy.load("en_core_web_lg")  # Medium French model
# bert_model = SentenceTransformer('dangvantuan/sentence-camembert-base')  # French BERT



# Basic text comparison
def calculate_similarity(student_answer, model_answer):
    # Preprocess texts
    doc1 = nlp(student_answer.lower())
    doc2 = nlp(model_answer.lower())
    
    # Remove stop words and punctuation
    tokens1 = [token.text for token in doc1 if not token.is_stop and not token.is_punct]
    tokens2 = [token.text for token in doc2 if not token.is_stop and not token.is_punct]
    
    # Join tokens back into strings
    text1 = ' '.join(tokens1)
    text2 = ' '.join(tokens2)
    
    # Calculate TF-IDF vectors
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform([text1, text2])
    
    # Calculate cosine similarity
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    
    return round(similarity * 100, 2)  # Convert to percentage

