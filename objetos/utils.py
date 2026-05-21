import math
import json
from sentence_transformers import SentenceTransformer

#Modelo de lenguaje para generar embeddings de texto. Se puede cambiar por otro modelo compatible con SentenceTransformers.
modelo = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

def generar_embedding(texto):
    """Convierte texto en vector numérico."""
    return modelo.encode(texto).tolist()

def similitud_coseno(vec1, vec2):
    """Calcula similitud entre dos vectores (0 a 1)."""
    dot  = sum(a * b for a, b in zip(vec1, vec2))
    mag1 = math.sqrt(sum(a ** 2 for a in vec1))
    mag2 = math.sqrt(sum(b ** 2 for b in vec2))
    if mag1 == 0 or mag2 == 0:
        return 0
    return dot / (mag1 * mag2)

def buscar_por_similitud(query, objetos_qs, umbral=0.3, top_n=20):
    """Devuelve objetos ordenados por similitud semántica al query."""
    query_vec = generar_embedding(query)

    resultados = []
    for obj in objetos_qs:
        vec = obj.get_embedding_vector()
        if vec:
            score = similitud_coseno(query_vec, vec)
            if score > umbral:
                resultados.append((score, obj))

    resultados.sort(key=lambda x: x[0], reverse=True)
    return [obj for score, obj in resultados[:top_n]]

def buscar_por_similitud_vec(query_vec, objetos_qs, umbral=0.65, top_n=3):
    """Igual que buscar_por_similitud pero recibe el vector ya calculado."""
    resultados = []
    for obj in objetos_qs:
        vec = obj.get_embedding_vector()
        if vec:
            score = similitud_coseno(query_vec, vec)
            if score > umbral:
                resultados.append((score, obj))
    resultados.sort(key=lambda x: x[0], reverse=True)
    return [obj for score, obj in resultados[:top_n]]