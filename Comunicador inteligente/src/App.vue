

<script setup lang="ts">
import { ref, watch, onUnmounted, onMounted } from 'vue'
import { getPredictions } from './services/predictionService'
import {
  getHistory,
  saveHistory,
  updateHistory,
  removeHistory,
   getFavorites,
  saveFavorite,
  removeFavorite,
   getSettings,
  saveSettings,
  type HistoryRecord,
  type FavoriteRecord
} from './services/dataService'

const message = ref('')
const history = ref<HistoryRecord[]>([])
const favorites = ref<FavoriteRecord[]>([])
const activePanel = ref<'none' | 'favorites' | 'history'>('none')
// Estado del panel de configuración.
const showSettings = ref(false)
// Tamaño de letra de la aplicación
type FontSize = 'small' | 'medium' | 'large'

const fontSize = ref<FontSize>('medium')

// Estado de edición del historial
const editingHistoryId = ref<number | null>(null)
const editedHistoryText = ref('')
const historyError = ref('')

// Estado de las predicciones
const suggestions = ref<string[]>([])
const isLoading = ref(false)
const predictionError = ref('')

// Identificador para evitar respuestas antiguas.
let latestRequestId = 0

const keyboardRows = [
  ['q','w','e','r','t','y','u','i','o','p'],
  ['a','s','d','f','g','h','j','k','l','ñ'],
  ['z','x','c','v','b','n','m']
]

// Solicitamos predicciones cuando cambia el texto.
watch(message, (newText, _oldText, onCleanup) => {
  const requestId = ++latestRequestId

  suggestions.value = []
  predictionError.value = ''

  if (!newText.trim()) {
    isLoading.value = false
    return
  }

  isLoading.value = true

  const timer = setTimeout(async () => {
    try {
      const result = await getPredictions(newText.trim())

      // Ignoramos respuestas de peticiones anteriores.
      if (requestId === latestRequestId) {
        suggestions.value = result.suggestions
      }

    } catch (error) {
      if (requestId === latestRequestId) {
        predictionError.value = 'No se pudieron obtener sugerencias.'
        console.error('Error de predicción:', error)
      }

    } finally {
      if (requestId === latestRequestId) {
        isLoading.value = false
      }
    }
  }, 300)

  onCleanup(() => clearTimeout(timer))
})

// Limpieza al abandonar el componente.
onUnmounted(() => {
  latestRequestId++
})

function insertText(value: string) {
  message.value += value
}

function addSpace() {
  if (message.value && !message.value.endsWith(' ')) {
    message.value += ' '
  }
}

function deleteCharacter() {
  message.value = message.value.slice(0, -1)
}

function clearMessage() {
  message.value = ''
}

function addSuggestion(value: string) {
  const current = message.value

  if (!current.trim()) {
    message.value = value + ' '
  } else if (/\s$/.test(current)) {
    message.value = current + value + ' '
  } else {
    message.value = current + ' ' + value + ' '
  }
}

// Cargar historial desde IndexedDB.
async function loadHistory() {
  try {
    const records = await getHistory()

    history.value = records.sort(
      (a, b) => b.createdAt - a.createdAt
    )
  } catch (error) {
    console.error('Error al cargar el historial:', error)
    historyError.value = 'No se pudo cargar el historial.'
  }
}

// Iniciar edición.
function editHistory(item: HistoryRecord) {
  editingHistoryId.value = item.id ?? null
  editedHistoryText.value = item.text
  historyError.value = ''
}

// Cancelar edición.
function cancelHistoryEdit() {
  editingHistoryId.value = null
  editedHistoryText.value = ''
  historyError.value = ''
}

// Guardar modificación.
async function saveHistoryEdit() {
  if (editingHistoryId.value === null) return

  try {
    await updateHistory(
      editingHistoryId.value,
      editedHistoryText.value
    )

    await loadHistory()
    cancelHistoryEdit()

  } catch (error) {
    console.error('Error al editar el historial:', error)
    historyError.value =
      'No se pudo guardar. Comprueba que el mensaje no esté duplicado.'
  }
}

// Eliminar una entrada.
async function deleteHistoryItem(id: number) {
  try {
    await removeHistory(id)
    await loadHistory()

    if (editingHistoryId.value === id) {
      cancelHistoryEdit()
    }
  } catch (error) {
    console.error('Error al eliminar el mensaje:', error)
    historyError.value = 'No se pudo eliminar el mensaje.'
  }
}


async function loadFavorites() {
  try {
    favorites.value = await getFavorites()
  } catch (error) {
    console.error('Error al cargar favoritos:', error)
  }
}


// Cargar el historial al abrir la aplicación.
onMounted(async () => {
  await loadHistory()
  await loadFavorites()

  try {
    const savedSettings = await getSettings()

    if (savedSettings) {
      await applyFontSize(savedSettings.fontSize)
    } else {
      applyFontSize('medium')
    }
  } catch (error) {
    console.error('Error al recuperar las preferencias:', error)
    applyFontSize('medium')
  }
})

async function speakMessage() {
  const text = message.value.trim()
  if (!text || !('speechSynthesis' in window)) return

  window.speechSynthesis.cancel()

  const utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = 'es-ES'
  utterance.rate = 0.9

  window.speechSynthesis.speak(utterance)

try {
  await saveHistory(text)
  await loadHistory()
} catch (error) {
  console.error('Error al guardar en el historial:', error)
} 
}

async function toggleFavorite() {
  const text = message.value.trim()
  if (!text) return

  try {
    const existing = favorites.value.find(
      item => item.text.trim().toLocaleLowerCase('es') ===
 
      text.toLocaleLowerCase('es')
    )

    if (existing?.id !== undefined) {
      await removeFavorite(existing.id)
    } else {
      await saveFavorite(text)
    }

    await loadFavorites()

  } catch (error) {
    console.error('Error al actualizar favoritos:', error)
  }
}

async function removeFavoriteItem(id: number) {
  try {
    await removeFavorite(id)
    await loadFavorites()
  } catch (error) {
    console.error('Error al eliminar favorito:', error)
  }
}


function useSavedMessage(text: string) {
  message.value = text
  activePanel.value = 'none'
}

async function applyFontSize(size: FontSize): Promise<void> {
  const sizes = {
    small: '14px',
    medium: '16px',
    large: '20px'
  }

  document.documentElement.style.setProperty(
    '--app-font-size',
    sizes[size]
  )

  fontSize.value = size

  try {
    await saveSettings({
      id: 'user-preferences',
      fontSize: size
    })
  } catch (error) {
    console.error('Error al guardar las preferencias:', error)
  }
}

</script>


<template>
  <main class="communicator">

    
    <section class="workspace">

      <div class="writing-area">
       
        <textarea
          id="message"
          v-model="message"
          placeholder="Escribe aquí lo que quieres comunicar..."
          aria-label="Escribe tu mensaje"
          rows="3"
        ></textarea>

        <div class="writing-actions">
          <span>{{ message.length }} caracteres</span>
          <button @click="clearMessage">Borrar texto</button>
        </div>
      </div>

     <section class="suggestions" aria-label="Sugerencias de palabras">

  <p v-if="isLoading" role="status">
    Buscando sugerencias...
  </p>

  <p v-else-if="predictionError" role="alert">
    {{ predictionError }}
  </p>

  <p v-else-if="suggestions.length === 0">
    No hay sugerencias disponibles.
  </p>

  <div v-else class="suggestion-list">
    <button
      v-for="word in suggestions"
      :key="word"
      class="suggestion"
      @click="addSuggestion(word)"
    >
      {{ word }}
    </button>
  </div>

</section>

      <section class="keyboard" aria-label="Teclado español">
        <div
          v-for="(row, index) in keyboardRows"
          :key="index"
          class="keyboard-row"
        >
          <button
            v-for="letter in row"
            :key="letter"
            class="key"
            @click="insertText(letter)"
            :aria-label="letter"
          >
            {{ letter }}
          </button>

          <button
            v-if="index === 2"
            class="key delete-key"
            @click="deleteCharacter"
            aria-label="Borrar último carácter"
          >⌫</button>
        </div>

        <div class="keyboard-row special-row">
          <button class="key special-key" @click="insertText('á')">á</button>
          <button class="key special-key" @click="insertText('é')">é</button>
          <button class="key special-key" @click="insertText('í')">í</button>
          <button class="key special-key" @click="insertText('ó')">ó</button>
          <button class="key special-key" @click="insertText('ú')">ú</button>
          <button class="key special-key" @click="insertText(',')">,</button>
          <button class="key special-key" @click="insertText('.')">.</button>
          <button class="key special-key" @click="insertText('?')">?</button>
        </div>

        <div class="keyboard-row">
          <button class="key space-key" @click="addSpace">
            ESPACIO
          </button>
        </div>
      </section>

      <button
        class="speak-button"
        @click="speakMessage"
        :disabled="!message.trim()"
      >
        <span></span>
        HABLAR
      </button>

      <div class="secondary-actions">
        <button @click="toggleFavorite">
          ♥ Favoritos
        </button>

        <button @click="activePanel = activePanel === 'history' ? 'none' : 'history'">
          ◷ Historial
        </button>
      </div>

      


<section
  v-if="activePanel === 'history'"
  class="saved-panel"
>
  <h2>Historial de mensajes</h2>

  <p v-if="historyError" role="alert">
    {{ historyError }}
  </p>

  <div
    v-for="item in history"
    :key="item.id"
    class="history-item"
  >
    <template v-if="editingHistoryId === item.id">
      <label :for="`history-edit-${item.id}`">
        Editar mensaje
      </label>

      <textarea
        :id="`history-edit-${item.id}`"
        v-model="editedHistoryText"
        rows="3"
      />

      <button class="history-btn history-btn-use" @click="saveHistoryEdit">
        Guardar cambios
      </button>

      <button class="history-btn history-btn-delete" @click="cancelHistoryEdit">
        Cancelar
      </button>
    </template>

    <template v-else>
      <p>{{ item.text }}</p>


<div class="history-item-actions">
     <button
  class="history-btn history-btn-use"
  @click="useSavedMessage(item.text)"
>
  Usar
</button>

<button
  class="history-btn history-btn-edit"
  @click="editHistory(item)"
>
  Editar
</button>

<button
  v-if="item.id !== undefined"
  class="history-btn history-btn-delete"
  @click="deleteHistoryItem(item.id)"
>
  Eliminar
</button>
</div>

    </template>
  </div>

  <p v-if="!history.length">
    Todavía no hay mensajes.
  </p>
</section>


<section
  v-if="activePanel === 'favorites'"
  class="saved-panel"
>
  <h2>Mis favoritos</h2>

  <div
    v-for="item in favorites"
    :key="item.id"
    class="favorite-item"
  >
    <p>{{ item.text }}</p>

    <button
      class="history-btn history-btn-use"
      @click="useSavedMessage(item.text)"
    >
      Usar
    </button>

    <button
      v-if="item.id !== undefined"
      class="history-btn history-btn-delete"
      @click="removeFavoriteItem(item.id)"
    >
      Eliminar de favoritos
    </button>
  </div>

  <p v-if="!favorites.length">
    Todavía no hay favoritos.
  </p>
</section>


      <button
        class="favorite-access"
        @click="activePanel = activePanel === 'favorites' ? 'none' : 'favorites'"
      >
        Ver mis expresiones favoritas
      </button>
     
      <!-- Panel de configuración -->
<section
  v-if="showSettings"
  class="saved-panel settings-panel"
  aria-labelledby="settings-title"
>
  <h2 id="settings-title">Configuración</h2>

  <p>Personaliza Hablando según tus necesidades.</p>

  <div class="setting-group">
  <h3>Tamaño de letra</h3>

  <p>Selecciona el tamaño que te resulte más cómodo:</p>

  <div class="font-size-options">
    <button
      @click="applyFontSize('small')"
      :aria-pressed="fontSize === 'small'"
    >
      Pequeño
    </button>

    <button
      @click="applyFontSize('medium')"
      :aria-pressed="fontSize === 'medium'"
    >
      Mediano
    </button>

    <button
      @click="applyFontSize('large')"
      :aria-pressed="fontSize === 'large'"
    >
      Grande
    </button>
  </div>
</div>

  <button @click="showSettings = false">
    Cerrar configuración
  </button>
</section>

    </section>

    <footer>

      <div class="brand">
     
        <h1> ✦ Comunicador inteligente</h1>
      <button
  class="settings"
  aria-label="Configuración"
:aria-expanded="showSettings"
  @click="showSettings = !showSettings"
>
  ⚙
</button>  
        
      </div>

     
     
    </footer>

  </main>
</template>
