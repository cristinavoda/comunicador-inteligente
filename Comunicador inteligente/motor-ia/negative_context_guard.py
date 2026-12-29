
from predictor import NGramPredictor
from corpus_es import TRAINING_SENTENCES


def predict_with_negation_guard(predictor, text, limit=5):
    """
    Predice palabras sin perder el contexto de una negación.

    Si existe 'no', solamente acepta contextos que
    también contengan esa negación.

    Si no encuentra candidatos válidos, devuelve [].
    """

    words = predictor.tokenize(text)

    if not words:
        return []

    # Si no hay negación, utilizamos el predictor original.
    if "no" not in words:
        return predictor.predict(text, limit)

    max_size = min(predictor.max_context, len(words))

    # Buscamos contextos de mayor a menor longitud.
    for size in range(max_size, 0, -1):

        context = tuple(words[-size:])

        # No aceptamos contextos que hayan perdido el "no".
        if "no" not in context:
            continue

        candidates = predictor.models[size].get(context)

        if candidates:
            return [
                word
                for word, count in candidates.most_common(limit)
            ]

    # No encontramos un contexto negativo válido.
    return []


def comparar_predicciones(predictor, frases):

    print("\n" + "=" * 65)
    print("COMPARACIÓN: PREDICTOR ORIGINAL vs NEGATIVE CONTEXT GUARD")
    print("=" * 65)

    for frase in frases:

        original = predictor.predict(frase)

        protegido = predict_with_negation_guard(
            predictor,
            frase
        )

        print(f"\nFRASE: {frase}")
        print("Original:          ", original)
        print("Con protección:    ", protegido)


if __name__ == "__main__":

    # Tres palabras de contexto para poder conservar
    # expresiones como "no me gusta".
    predictor = NGramPredictor(max_context=3)
    predictor.train(TRAINING_SENTENCES)

    frases = [
        "no quiero",
        "no me gusta",
        "no necesito",
        "me gusta",
        "necesito",
        "quiero",
    ]

    comparar_predicciones(predictor, frases)

    print("\nPRUEBA FINALIZADA")
