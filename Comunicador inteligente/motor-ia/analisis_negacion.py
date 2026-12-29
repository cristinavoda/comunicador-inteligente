
from predictor import NGramPredictor
from corpus_es import TRAINING_SENTENCES, TEST_SENTENCES

def jaccard(pred_a, pred_b):
    """Calcula la similitud entre dos listas de predicciones."""
    a = set(pred_a)
    b = set(pred_b)

    union = a | b

    if not union:
        return None

    return len(a & b) / len(union)


def analizar_par(predictor, positivo, negativo):
    """Compara dos contextos afirmativo y negativo."""

    pred_pos = predictor.predict(positivo, limit=5)
    pred_neg = predictor.predict(negativo, limit=5)

    comunes = set(pred_pos) & set(pred_neg)
    diferentes = set(pred_pos) ^ set(pred_neg)

    similitud = jaccard(pred_pos, pred_neg)

    print("\n" + "=" * 55)
    print(f"AFIRMATIVO: {positivo}")
    print(f"NEGATIVO:   {negativo}")
    print("-" * 55)

    print("Predicciones afirmativas:", pred_pos)
    print("Predicciones negativas:  ", pred_neg)

    print("Palabras compartidas:", sorted(comunes))
    print("Palabras diferentes:", sorted(diferentes))

    if similitud is None:
        print("Solapamiento Jaccard: N/A")
        print("DIAGNÓSTICO: sin datos para comparar.")
    else:
        print(f"Solapamiento Jaccard: {similitud:.2%}")

        if similitud == 1:
            print("DIAGNÓSTICO: predicciones idénticas.")
        elif similitud >= 0.5:
            print("DIAGNÓSTICO: solapamiento elevado.")
        else:
            print("DIAGNÓSTICO: predicciones diferenciadas.")
   
    return similitud


def analizar_negacion(predictor):

    pares = [
        ("quiero", "no quiero"),
        ("me gusta", "no me gusta"),
        ("puedo", "no puedo"),
        ("necesito", "no necesito"),
    ]

    resultados = []

    for positivo, negativo in pares:
        similitud = analizar_par(
            predictor,
            positivo,
            negativo
        )

        resultados.append((positivo, negativo, similitud))

    print("\n" + "=" * 55)
    print("RESUMEN DE SIMILITUD SEMÁNTICA")
    print("=" * 55)

    for positivo, negativo, similitud in resultados:

        if similitud is None:
            resultado = "N/A (sin datos)"
        else:
            resultado = f"{similitud:.2%}"

        print(
            f"{positivo:15} / {negativo:15} "
            f"-> {resultado}"
        )


def comprobar_tokenizacion(predictor):

    print("\n" + "=" * 55)
    print("ANÁLISIS DE TOKENIZACIÓN")
    print("=" * 55)

    frases = [
        "quiero",
        "no quiero",
        "me gusta",
        "no me gusta",
    ]

    for frase in frases:
        palabras = predictor.tokenize(frase)

        print(f"\nFrase: {frase}")
        print("Tokens:", palabras)

        max_size = min(
            predictor.max_context,
            len(palabras)
        )

        contexto = tuple(palabras[-max_size:])

        print("Contexto utilizado:", contexto)


def evaluar_corpus(predictor):

    print("\n" + "=" * 55)
    print("EVALUACIÓN DE FRASES DE TEST")
    print("=" * 55)

    total = 0
    sin_predicciones = 0

    for frase in TEST_SENTENCES:

        palabras = predictor.tokenize(frase)

        if len(palabras) < 2:
            continue

        contexto = " ".join(palabras[:-1])
        esperada = palabras[-1]

        predicciones = predictor.predict(contexto, limit=5)

        total += 1

        if not predicciones:
            sin_predicciones += 1

        acierto = esperada in predicciones

        print(f"\nFrase: {frase}")
        print(f"Contexto: {contexto}")
        print(f"Esperada: {esperada}")
        print(f"Predicciones: {predicciones}")
        print(f"Resultado: {'ACIERTO' if acierto else 'FALLO'}")

    print("\nTotal de casos:", total)
    print("Sin predicciones:", sin_predicciones)


if __name__ == "__main__":

    predictor = NGramPredictor(max_context=2)

    predictor.train(TRAINING_SENTENCES)

    analizar_negacion(predictor)

    comprobar_tokenizacion(predictor)

    evaluar_corpus(predictor)

    print("\nANÁLISIS FINALIZADO")
