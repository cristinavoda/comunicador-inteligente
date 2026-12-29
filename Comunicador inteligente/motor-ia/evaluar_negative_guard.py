
from predictor import NGramPredictor
from corpus_es import TRAINING_SENTENCES
from negative_context_guard import predict_with_negation_guard


# Cada caso contiene:
# frase introducida, palabra esperada y tipo de contexto.
TEST_CASES = [
    # Negaciones con datos en el corpus
    ("no quiero", "salir", "negativo"),
    ("no quiero", "comer", "negativo"),
    ("no quiero", "escuchar", "negativo"),
    ("no me gusta", "el", "negativo"),
    ("no me gusta", "esperar", "negativo"),

    # Negaciones sin datos suficientes
    ("no necesito", "ayuda", "negativo"),
    ("no puedo", "salir", "negativo"),
    ("no quiero beber", "agua", "negativo"),

    # Contextos afirmativos
    ("quiero", "comer", "afirmativo"),
    ("quiero", "beber", "afirmativo"),
    ("me gusta", "bailar", "afirmativo"),
    ("necesito", "ayuda", "afirmativo"),
    ("necesito", "descansar", "afirmativo"),
    ("quiero escuchar", "música", "afirmativo"),
]


def evaluar(predictor):

    resultados = {
        "original": {
            "aciertos": 0,
            "cobertura": 0,
            "total": 0,
        },
        "protegido": {
            "aciertos": 0,
            "cobertura": 0,
            "total": 0,
        },
    }

    print("\n" + "=" * 70)
    print("EVALUACIÓN DEL NEGATIVE CONTEXT GUARD")
    print("=" * 70)

    for frase, esperada, tipo in TEST_CASES:

        original = predictor.predict(frase)

        protegido = predict_with_negation_guard(
            predictor, frase
        )

        print(f"\nFrase: {frase}")
        print(f"Tipo: {tipo}")
        print(f"Esperada: {esperada}")
        print(f"Original: {original}")
        print(f"Protegido: {protegido}")

        for nombre, predicciones in [
            ("original", original),
            ("protegido", protegido),
        ]:

            datos = resultados[nombre]
            datos["total"] += 1

            if predicciones:
                datos["cobertura"] += 1

            if esperada in predicciones:
                datos["aciertos"] += 1

    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)

    for nombre, datos in resultados.items():

        total = datos["total"]

        precision_top5 = (
            datos["aciertos"] / total * 100
        )

        cobertura = (
            datos["cobertura"] / total * 100
        )

        print(f"\n{nombre.upper()}")
        print(
            f"Aciertos Top-5: "
            f"{datos['aciertos']}/{total} "
            f"({precision_top5:.2f} %)"
        )
        print(
            f"Cobertura: "
            f"{datos['cobertura']}/{total} "
            f"({cobertura:.2f} %)"
        )


if __name__ == "__main__":

    predictor = NGramPredictor(max_context=3)
    predictor.train(TRAINING_SENTENCES)

    evaluar(predictor)

    print("\nEVALUACIÓN FINALIZADA")
