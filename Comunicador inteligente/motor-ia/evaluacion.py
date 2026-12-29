
"""
Evaluación del motor predictivo de Comunicador inteligente.

Calcula:
- Top-1: porcentaje de palabras acertadas en primera posición.
- Top-3: porcentaje de palabras presentes entre las tres primeras.
- Top-5: porcentaje de palabras presentes entre las cinco primeras.
- Cobertura: porcentaje de casos en los que el modelo propone algo.
"""


from predictor import NGramPredictor
from corpus_es import TRAINING_SENTENCES, TEST_SENTENCES


def create_test_cases(sentences):
    """
    Extrae contextos y palabras esperadas de las frases
    reservadas para evaluación.
    """
    cases = []

    for sentence in sentences:
        words = sentence.lower().split()

        for position in range(1, len(words)):
            context = " ".join(words[:position])
            expected = words[position]
            cases.append((context, expected))

    return cases


def evaluate_model(max_context, test_cases):
    predictor = NGramPredictor(max_context=max_context)
    predictor.train(TRAINING_SENTENCES)

    total = len(test_cases)
    hits = {1: 0, 3: 0, 5: 0}
    covered = 0

    for context, expected in test_cases:
        predictions = predictor.predict(context, limit=5)

        if predictions:
            covered += 1

        for k in hits:
            if expected in predictions[:k]:
                hits[k] += 1

    results = {
        "top1": hits[1] / total * 100,
        "top3": hits[3] / total * 100,
        "top5": hits[5] / total * 100,
        "coverage": covered / total * 100,
    }

    return predictor, results


def show_negation_tests(predictor):
    print("\n--- PRUEBAS DE NEGACIÓN ---")

    contexts = [
        "quiero",
        "no quiero",
        "me gusta",
        "no me gusta",
    ]

    for context in contexts:
        predictions = predictor.predict(context, limit=5)
        print(f"{context:15} -> {predictions}")


def main():
    test_cases = create_test_cases(TEST_SENTENCES)

    print("====================================")
    print(" EVALUACIÓN REAL DEL PREDICTOR")
    print("====================================")

    print(f"Frases de entrenamiento: {len(TRAINING_SENTENCES)}")
    print(f"Frases de evaluación: {len(TEST_SENTENCES)}")
    print(f"Casos evaluados: {len(test_cases)}")

    best_predictor = None

    for context_size in [1, 2, 3]:

        predictor, results = evaluate_model(
            context_size,
            test_cases
        )

        print(f"\n--- CONTEXTO: {context_size} palabra(s) ---")
        print(f"Top-1: {results['top1']:.2f} %")
        print(f"Top-3: {results['top3']:.2f} %")
        print(f"Top-5: {results['top5']:.2f} %")
        print(f"Cobertura: {results['coverage']:.2f} %")

        if context_size == 3:
            best_predictor = predictor

    show_negation_tests(best_predictor)

    print("\n====================================")
    print(" FIN DE LA EVALUACIÓN")
    print("====================================")


if __name__ == "__main__":
    main()
