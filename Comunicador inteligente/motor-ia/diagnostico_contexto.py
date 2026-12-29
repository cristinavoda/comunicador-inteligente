
from predictor import NGramPredictor
from corpus_es import TRAINING_SENTENCES


def diagnosticar_contexto(predictor, frase):

    palabras = predictor.tokenize(frase)

    print("\n" + "=" * 60)
    print("FRASE:", frase)
    print("TOKENS:", palabras)

    if not palabras:
        print("Sin palabras para analizar.")
        return

    max_size = min(predictor.max_context, len(palabras))

    print("\nContextos examinados:")

    contexto_encontrado = False

    for size in range(max_size, 0, -1):

        contexto = tuple(palabras[-size:])
        candidatos = predictor.models[size].get(contexto)

        print(f"\nLongitud: {size}")
        print("Contexto:", contexto)

        if candidatos:
            print("Candidatos:", candidatos.most_common(5))
            print("RESULTADO: contexto encontrado")

            if size < max_size:
                print("AVISO: retroceso a contexto más corto")

            contexto_encontrado = True
            break

        else:
            print("RESULTADO: sin datos")

    if not contexto_encontrado:
        print("\nNo se encontró ningún contexto.")

    # Comprobar si existe una negación en la frase
    tiene_negacion = "no" in palabras

    print("\n¿Contiene negación?:", tiene_negacion)

    if tiene_negacion and contexto_encontrado:

        contexto_real = tuple(
            palabras[-size:]
        )

        if "no" not in contexto_real:
            print("ALERTA: la negación se ha perdido del contexto utilizado.")

    print("\nPredicción final:")
    print(predictor.predict(frase))


if __name__ == "__main__":

    predictor = NGramPredictor(max_context=2)
    predictor.train(TRAINING_SENTENCES)

    frases = [
        "quiero",
        "no quiero",
        "me gusta",
        "no me gusta",
        "necesito",
        "no necesito",
    ]

    for frase in frases:
        diagnosticar_contexto(predictor, frase)

    print("\nDIAGNÓSTICO FINALIZADO")
