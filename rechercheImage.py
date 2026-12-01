import cv2
import os
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

IMAGE_DIR = "Images"

#extraction de l'histogramme d'une image
def extract_histogram(image_path):
    img = cv2.imread(image_path) #lire l'image
    hist = cv2.calcHist([img], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256]) #calculer l'histogramme des couleurs
    hist = cv2.normalize(hist, hist).flatten() #normaliser et aplatir en un seul tableau
    return hist

#chargement de toutes les images
image_paths = []
image_histograms = []
for filename in os.listdir(IMAGE_DIR):
    if filename.lower().endswith((".jpg", ".jpeg", ".png")):
        path = os.path.join(IMAGE_DIR, filename)
        image_paths.append(path)
        image_histograms.append(extract_histogram(path))
image_histograms = np.array(image_histograms)

def image_search(query_image_path):
    query_hist = extract_histogram(query_image_path) #extraire l'histogramme de l'image requête
    scores = cosine_similarity([query_hist], image_histograms)[0] #comparer avec toutes les images
    ranked = scores.argsort()[::-1]
    results = []
    for i in ranked[:5]:
        results.append((image_paths[i], f"{scores[i]:.4f}"))
    return results
