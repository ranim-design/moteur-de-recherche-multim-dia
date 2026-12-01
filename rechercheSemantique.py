import nltk
import os
import sys
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer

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

#chargement le modele d'encodage des documents
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2') #importation du modele
doc_embeddings = model.encode(sentences) #le model transforme le document en sa encodation

def semantic_search(query):
    query_embedding = model.encode([query]) #le model ai transforme la query en sa encodation
    scores = cosine_similarity(query_embedding, doc_embeddings)[0] #determination des similarités
    ranked = scores.argsort()[::-1]
    results = []
    for i in ranked:
        if scores[i] > 0:
            results.append((filenames[i], f"{scores[i]:.4f}"))
    return results

if __name__ == "__main__":
    query = sys.argv[1]
    results = semantic_search(query)
    for filename, score in results:
        print(f"{filename}|{score}")