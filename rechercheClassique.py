import nltk
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_DIR = "Data"

#chargement des stopwords
stopwordsList = set(nltk.corpus.stopwords.words('french'))

#chargement et nettoyage des documents
sentences = []
filenames = []
for i in range(1, 11):
    with open(os.path.join(DATA_DIR, f"doc{i}.txt"), "r", encoding="utf-8") as f:
        ch = f.read()
        words = nltk.word_tokenize(ch)
        filtered = [w.lower() for w in words if w.lower() not in stopwordsList and w.isalpha()]
        sentences.append(" ".join(filtered))
        filenames.append(f"doc{i}.txt")

#construction de la matrice TF-IDF
vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(sentences) #les TF-IDF de chaque mot dans chaque document

def classic_search(query):
    query_words = nltk.word_tokenize(query)
    clean_query = " ".join([w.lower() for w in query_words if w.lower() not in stopwordsList and w.isalpha()]) #suppression des mots vides de la requête
    query_vector = vectorizer.transform([clean_query]) #même chose mais seulement pour les mots à rechercher
    scores = cosine_similarity(query_vector, tfidf_matrix)[0] #determination des similarités entre les deux
    ranked = scores.argsort()[::-1]
    results = []
    for i in ranked:
        if scores[i] > 0:
            results.append((filenames[i], f"{scores[i]:.4f}"))
    return results