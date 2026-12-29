
from collections import Counter, defaultdict
import re


class NGramPredictor:
    """
    Predictor estadístico de palabras mediante bigramas y trigramas.

    Aprende qué palabras suelen aparecer después de un contexto.
    No utiliza un LLM ni necesita conexión a Internet.
    """

    def __init__(self, max_context=2):
        self.max_context = max_context
        self.models = {
            size: defaultdict(Counter)
            for size in range(1, max_context + 1)
        }

    def tokenize(self, text):
        """Divide el texto en palabras y normaliza a minúsculas."""
        return re.findall(r"\b\w+\b", text.lower(), flags=re.UNICODE)

    def train(self, sentences):
        """Aprende relaciones entre palabras a partir de frases."""
        for sentence in sentences:
            words = self.tokenize(sentence)

            for position, word in enumerate(words):
                for size in range(1, self.max_context + 1):
                    if position >= size:
                        context = tuple(words[position-size:position])
                        self.models[size][context][word] += 1

    def predict(self, text, limit=5):
        """Devuelve las palabras más frecuentes para el contexto."""
        words = self.tokenize(text)

        if not words:
            return []

        # Primero intenta utilizar el contexto más largo.
        max_size = min(self.max_context, len(words))

        for size in range(max_size, 0, -1):
            context = tuple(words[-size:])
            candidates = self.models[size].get(context)

            if candidates:
                return [
                    word
                    for word, count in candidates.most_common(limit)
                ]

        return []


if __name__ == "__main__":

    # Frases de prueba: datos ficticios para comprobar el algoritmo.
    training_sentences = [
        "quiero beber agua",
        "quiero beber agua",
        "quiero beber zumo",
        "quiero comer fruta",
        "quiero comer algo",
        "quiero descansar",
        "necesito beber agua",
        "necesito ayuda",
        "me gusta la música",
        "me gusta pasear",
        "quiero escuchar música",
        "quiero ir a casa",
        "quiero ir al parque",
    ]

    predictor = NGramPredictor(max_context=2)
    predictor.train(training_sentences)

    test_phrases = [
        "quiero",
        "quiero beber",
        "me gusta",
        "necesito",
    ]

    for phrase in test_phrases:
        suggestions = predictor.predict(phrase)

        print(f"\nTexto: {phrase}")
        print(f"Sugerencias: {suggestions}")
