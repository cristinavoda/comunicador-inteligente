
export interface PredictionResponse {
  text: string
  suggestions: string[]
}

// URL del backend según el entorno.
const API_URL = import.meta.env.VITE_AI_API_URL || 'http://127.0.0.1:8000'

export async function getPredictions(
  text: string
): Promise<PredictionResponse> {

  const response = await fetch(`${API_URL}/api/predict`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ text })
  })

  if (!response.ok) {
    throw new Error(
      `Error al solicitar predicciones: ${response.status}`
    )
  }

  return await response.json() as PredictionResponse
}
