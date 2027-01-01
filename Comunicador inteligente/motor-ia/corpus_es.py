
"""
Corpus de español para Comunicador inteligente.

Las frases de TEST no se utilizan durante el entrenamiento.
Datos sintéticos creados para experimentación.
"""

TRAINING_SENTENCES = [
    # Necesidades
    "quiero beber agua",
    "quiero beber zumo",
    "quiero comer fruta",
    "quiero comer pan",
    "quiero descansar",
    "quiero pasear",
    "quiero escuchar música",
    "quiero ver televisión",
    "necesito ayuda",
    "necesito descansar",
    "necesito beber agua",
    "necesito ir al baño",

    # Actividades
    "quiero ir a casa",
    "quiero ir al parque",
    "vamos a pasear",
    "vamos a comer",
    "vamos a casa",
    "quiero jugar contigo",
    "quiero leer un libro",
    "quiero escuchar canciones",

    # Preferencias
    "me gusta la música",
    "me gusta bailar",
    "me gusta pasear",
    "me gusta la fruta",
    "me gusta ver películas",
    "prefiero estar tranquilo",
    "prefiero comer fruta",

    # Negaciones
    "no quiero salir",
    "no quiero comer más",
    "no me gusta el ruido",
    "no me gusta esperar",
    "no quiero escuchar música",

    # Estados y sensaciones
    "tengo hambre",
    "tengo sed",
    "tengo sueño",
    "tengo frío",
    "tengo calor",
    "estoy contento",
    "estoy triste",
    "estoy cansado",
    "estoy enfermo",
    "estoy tranquilo",

    # Comunicación
    "por favor ayúdame",
    "muchas gracias",
    "buenos días",
    "buenas noches",
    "quiero hablar contigo",
    "necesito decir algo",
]


# Frases reservadas para evaluación.
# Ninguna de estas frases completas aparece en entrenamiento.

TEST_SENTENCES = [
    "quiero beber leche",
    "quiero comer arroz",
    "quiero preparar la cena",
    "necesito tomar agua",
    "necesito salir fuera",
    "vamos a escuchar música",
    "vamos a ver una película",
    "me gusta escuchar canciones",
    "me gusta comer chocolate",
    "no quiero salir ahora",
    "no quiero tomar café",
    "no me gusta la televisión",
    "tengo mucho frío",
    "tengo bastante hambre",
    "estoy muy contento",
    "estoy un poco cansado",
    "prefiero escuchar música",
    "prefiero quedarme en casa",
    "quiero hablar con mamá",
    "necesito ir a casa",
]
