
<script setup lang="ts">
import { computed, ref } from 'vue'

const message = ref('')
const history = ref<string[]>([])
const favorites = ref<string[]>([])
const activePanel = ref<'none' | 'favorites' | 'history'>('none')

const keyboardRows = [
  ['q','w','e','r','t','y','u','i','o','p'],
  ['a','s','d','f','g','h','j','k','l','ñ'],
  ['z','x','c','v','b','n','m']
]

const suggestions = computed(() => {
  const text = message.value.trim().toLowerCase()
  const lastWord = text.split(/\s+/).pop() || ''

  const dictionary: Record<string, string[]> = {
    'quiero': ['comer', 'agua', 'descansar'],
    'hola': ['¿cómo estás?', 'buenos días', '¿qué tal?'],
    'estoy': ['bien', 'cansado/a', 'contento/a'],
    'necesito': ['ayuda', 'agua', 'descansar'],
    'vamos': ['a pasear', 'a casa', 'al parque']
  }

  return dictionary[lastWord] || ['quiero', 'necesito', 'me gusta']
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
  const current = message.value.trimEnd()
  const words = current.split(/\s+/)
  words.pop()

  message.value = [...words, value].filter(Boolean).join(' ') + ' '
}

function speakMessage() {
  const text = message.value.trim()
  if (!text || !('speechSynthesis' in window)) return

  window.speechSynthesis.cancel()

  const utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = 'es-ES'
  utterance.rate = 0.9

  window.speechSynthesis.speak(utterance)

  if (!history.value.includes(text)) {
    history.value.unshift(text)
  }
}

function toggleFavorite() {
  const text = message.value.trim()
  if (!text) return

  if (favorites.value.includes(text)) {
    favorites.value = favorites.value.filter(item => item !== text)
  } else {
    favorites.value.unshift(text)
  }
}

function useSavedMessage(text: string) {
  message.value = text
  activePanel.value = 'none'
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
     
        <div class="suggestion-list">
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

      <section v-if="activePanel === 'history'" class="saved-panel">
        <h2>Historial de mensajes</h2>
        <button v-for="item in history" :key="item" @click="useSavedMessage(item)">
          {{ item }}
        </button>
        <p v-if="!history.length">Todavía no hay mensajes.</p>
      </section>

      <section v-if="activePanel === 'favorites'" class="saved-panel">
        <h2>Mis favoritos</h2>
        <button v-for="item in favorites" :key="item" @click="useSavedMessage(item)">
          {{ item }}
        </button>
        <p v-if="!favorites.length">Todavía no hay favoritos.</p>
      </section>

      <button
        class="favorite-access"
        @click="activePanel = activePanel === 'favorites' ? 'none' : 'favorites'"
      >
        Ver mis expresiones favoritas
      </button>

    </section>

    <footer>

      <div class="brand">
     
        <div>
          <h1> ✦ Comunicador inteligente</h1>
          <p>Tu comunicación., tus palabras, tu autonomía.</p>
        </div>
      </div>
      <button class="settings" aria-label="Configuración">⚙</button>
     
    </footer>

  </main>
</template>
