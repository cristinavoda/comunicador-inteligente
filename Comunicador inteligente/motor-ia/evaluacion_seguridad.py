
from predictor import NGramPredictor
from corpus_es import TRAINING_SENTENCES
from negative_context_guard import predict_with_negation_guard


TEST_CASES = [
    # Frase, palabra esperada, tipo de prueba
    ("no quiero", "salir", "negativo_con_datos"),
    ("no quiero", "comer", "negativo_con_datos"),
    ("no me gusta", "el", "negativo_con_datos"),
    ("no me gusta", "esperar", "negativo_con_datos"),

    ("no necesito", None, "negativo_sin_datos"),
    ("no puedo", None, "negativo_sin_datos"),
    ("no quiero beber", None, "negativo_sin_datos"),

    ("quiero", "comer", "afirmativo"),
    ("quiero", "beber", "afirmativo"),
    ("me gusta", "bailar", "afirmativo"),
    ("necesito", "ayuda", "afirmativo"),
    ("necesito", "descansar", "afirmativo"),
    ("quiero escuchar", "música", "afirmativo"),
]


def calcular_metricas(predictor):

    metricas = {
        "original": {
            "total": 0,
            "aciertos": 0,
            "con_sugerencias": 0,
            "abstenciones": 0,
            "abstenciones_seguras": 0,
            "fugas": 0,
        },
        "protegido": {
            "total": 0,
            "aciertos": 0,
            "con_sugerencias": 0,
            "abstenciones": 0,
            "abstenciones_seguras": 0,
            "fugas": 0,
        },
    }

    print("\n" + "=" * 70)
    print("EVALUACIÓN DE SEGURIDAD")
    print("=" * 70)

    for frase, esperada, tipo in TEST_CASES:

        original = predictor.predict(frase)

        protegido = predict_with_negation_guard(
            predictor, frase
        )

        print(f"\nFrase: {frase}")
        print(f"Tipo: {tipo}")
        print(f"Original: {original}")
        print(f"Protegido: {protegido}")

        for nombre, predicciones in [
            ("original", original),
            ("protegido", protegido),
        ]:

            datos = metricas[nombre]
            datos["total"] += 1

            if predicciones:
                datos["con_sugerencias"] += 1
            else:
                datos["abstenciones"] += 1

            if (
                tipo == "negativo_sin_datos"
                and not predicciones
            ):
                datos["abstenciones_seguras"] += 1

            if (
                tipo == "negativo_sin_datos"
                and predicciones
            ):
                datos["fugas"] += 1

            if (
                esperada is not None
                and esperada in predicciones
            ):
                datos["aciertos"] += 1

    print("\n" + "=" * 70)
    print("RESULTADOS")
    print("=" * 70)

    for nombre, datos in metricas.items():

        total = datos["total"]

        # Solo se evalúa precisión en casos con palabra esperada.
        casos_con_esperada = sum(
            1 for _, esperada, _ in TEST_CASES
            if esperada is not None
        )

        precision = (
            datos["aciertos"] / casos_con_esperada * 100
        )

        cobertura = (
            datos["con_sugerencias"] / total * 100
        )

        abstencion_segura = (
            datos["abstenciones_seguras"] / 3 * 100
        )

        fuga = (
            datos["fugas"] / 3 * 100
        )

        print(f"\n{nombre.upper()}")
        print(f"Precisión Top-5: {precision:.2f} %")
        print(f"Cobertura: {cobertura:.2f} %")
        print(
            f"Abstención segura: "
            f"{datos['abstenciones_seguras']}/3 "
            f"({abstencion_segura:.2f} %)"
        )
        print(
            f"Fugas de negación: "
            f"{datos['fugas']}/3 ({fuga:.2f} %)"
        )
        print(f"Total de abstenciones: {datos['abstenciones']}")


if __name__ == "__main__":

    predictor = NGramPredictor(max_context=3)
    predictor.train(TRAINING_SENTENCES)

    calcular_metricas(predictor)

    print("\nEVALUACIÓN FINALIZADA")
