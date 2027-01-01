
const DB_NAME = 'HablandoDB'
const DB_VERSION = 2

const STORES = [
  'messages',
  'favorites',
  'history',
  'vocabulary',
  'settings'
] as const

let dbPromise: Promise<IDBDatabase> | null = null

// Normalizamos únicamente para comparar, nunca para mostrar.
function normalizeText(value: string): string {
  return value.trim().toLocaleLowerCase('es')
}

// Abrir la base de datos.
export function openDatabase(): Promise<IDBDatabase> {
  if (dbPromise) return dbPromise

  dbPromise = new Promise((resolve, reject) => {
    const request = indexedDB.open(DB_NAME, DB_VERSION)

    request.onupgradeneeded = () => {
      const db = request.result

      for (const store of STORES) {
        if (!db.objectStoreNames.contains(store)) {
          db.createObjectStore(store, {
            keyPath: 'id',
            autoIncrement: true
          })
        }
      }
    }

    request.onsuccess = () => {
      const db = request.result

      db.onversionchange = () => {
        db.close()
        dbPromise = null
      }

      resolve(db)
    }

    request.onerror = () => {
      dbPromise = null
      reject(request.error)
    }

    request.onblocked = () => {
      dbPromise = null
      reject(new Error('La base de datos está bloqueada.'))
    }
  })

  return dbPromise
}

// Tipos de registros.
export interface MessageRecord {
  id?: number
  text: string
  createdAt: number
}

export interface FavoriteRecord {
  id?: number
  text: string
  createdAt: number
 updatedAt?: number
}

export interface HistoryRecord {
  id?: number
  text: string
  createdAt: number
}

export interface VocabularyRecord {
  id?: number
  word: string
  createdAt: number
}

// Preferencias de accesibilidad y apariencia
export type ThemeMode = 'light' | 'dark' | 'system'

export interface SettingsRecord {
  id: string
  fontSize: 'small' | 'medium' | 'large'
  accentColor?: string
  theme?: ThemeMode
   
}

type TextRecord = {
  id?: number
  text: string
  createdAt: number
}

type WordRecord = {
  id?: number
  word: string
  createdAt: number
}

// Guardar sin duplicados.
// La comprobación y la escritura se realizan
// dentro de una misma transacción.
// Guardar preferencias
export async function saveSettings(
  settings: SettingsRecord
): Promise<void> {
  const db = await openDatabase()

  return new Promise((resolve, reject) => {
    const transaction = db.transaction('settings', 'readwrite')

    transaction.objectStore('settings').put(settings)

    transaction.oncomplete = () => resolve()
    transaction.onerror = () => reject(transaction.error)
    transaction.onabort = () => reject(transaction.error)
  })
}

// Recuperar preferencias
export async function getSettings(): Promise<SettingsRecord | undefined> {
  const db = await openDatabase()

  return new Promise((resolve, reject) => {
    const transaction = db.transaction('settings', 'readonly')

    const request = transaction.objectStore('settings').get('user-preferences')

    request.onsuccess = () => {
      resolve(request.result as SettingsRecord | undefined)
    }

    request.onerror = () => reject(request.error)
  })
}

async function saveUniqueRecord<T extends TextRecord | WordRecord>(
  storeName: string,
  record: T,
  field: 'text' | 'word'
): Promise<IDBValidKey> {
  const db = await openDatabase()

  return new Promise((resolve, reject) => {
    const transaction = db.transaction(storeName, 'readwrite')
    const store = transaction.objectStore(storeName)

    let savedId: IDBValidKey | undefined

    const request = store.getAll()

    request.onsuccess = () => {
      const records = request.result as T[]

      const getValue = (item: T): string => {
        return field === 'text'
          ? (item as TextRecord).text
          : (item as WordRecord).word
      }

      const normalizedValue = normalizeText(getValue(record))

      const existing = records.find(
        item => normalizeText(getValue(item)) === normalizedValue
      )

      if (existing?.id !== undefined) {
        savedId = existing.id
        return
      }

      const addRequest = store.add(record)

      addRequest.onsuccess = () => {
        savedId = addRequest.result
      }
    }

    request.onerror = () => {
      transaction.abort()
    }

    transaction.oncomplete = () => {
      if (savedId === undefined) {
        reject(new Error('No se pudo guardar el registro.'))
      } else {
        resolve(savedId)
      }
    }

    transaction.onerror = () => {
      reject(transaction.error)
    }

    transaction.onabort = () => {
      reject(transaction.error ?? new Error('Transacción cancelada.'))
    }
  })
}


// Recuperar registros.
async function getAllRecords<T>(storeName: string): Promise<T[]> {
  const db = await openDatabase()

  return new Promise((resolve, reject) => {
    const transaction = db.transaction(storeName, 'readonly')
    const request = transaction.objectStore(storeName).getAll()

    request.onsuccess = () => {
      resolve(request.result as T[])
    }

    request.onerror = () => {
      reject(request.error)
    }
  })
}

// Eliminar un registro.
async function deleteRecord(
  storeName: string,
  id: IDBValidKey
): Promise<void> {
  const db = await openDatabase()

  return new Promise((resolve, reject) => {
    const transaction = db.transaction(storeName, 'readwrite')

    transaction.objectStore(storeName).delete(id)

    transaction.oncomplete = () => resolve()
    transaction.onerror = () => reject(transaction.error)
    transaction.onabort = () => reject(transaction.error)
  })
}

// MENSAJES
export function saveMessage(text: string) {
  const cleanText = text.trim()
  if (!cleanText) return Promise.reject(new Error('Mensaje vacío.'))

  return saveUniqueRecord<MessageRecord>(
    'messages',
    { text: cleanText, createdAt: Date.now() },
    'text'
  )
}

export function getMessages() {
  return getAllRecords<MessageRecord>('messages')
}

// FAVORITOS
export function saveFavorite(text: string) {
  const cleanText = text.trim()
  if (!cleanText) return Promise.reject(new Error('Favorito vacío.'))

  return saveUniqueRecord<FavoriteRecord>(
    'favorites',
    { text: cleanText, createdAt: Date.now() },
    'text'
  )
}

export function getFavorites() {
  return getAllRecords<FavoriteRecord>('favorites')
}

// HISTORIAL
export function saveHistory(text: string) {
  const cleanText = text.trim()
  if (!cleanText) return Promise.reject(new Error('Historial vacío.'))

  return saveUniqueRecord<HistoryRecord>(
    'history',
    { text: cleanText, createdAt: Date.now() },
    'text'
  )
}

export function getHistory() {
  return getAllRecords<HistoryRecord>('history')
}


export async function updateHistory(
  id: number,
  newText: string
): Promise<void> {
  const cleanText = newText.trim()

  if (!cleanText) {
    throw new Error('El mensaje no puede estar vacío.')
  }

  const db = await openDatabase()

  return new Promise((resolve, reject) => {
    const transaction = db.transaction('history', 'readwrite')
    const store = transaction.objectStore('history')

    const request = store.get(id)

    request.onsuccess = () => {
      const existing = request.result as HistoryRecord | undefined

      if (!existing) {
        transaction.abort()
        return
      }

      const normalizedText = normalizeText(cleanText)

      const checkRequest = store.getAll()

      checkRequest.onsuccess = () => {
        const records = checkRequest.result as HistoryRecord[]

        const duplicate = records.some(
          item =>
            item.id !== id &&
            normalizeText(item.text) === normalizedText
        )

        if (duplicate) {
          transaction.abort()
          return
        }

        store.put({
          ...existing,
          text: cleanText,
          updatedAt: Date.now()
        })
      }
    }

    transaction.oncomplete = () => resolve()

    transaction.onerror = () => {
      reject(transaction.error)
    }

    transaction.onabort = () => {
      reject(
        transaction.error ??
        new Error('No se pudo actualizar el mensaje.')
      )
    }
  })
}


// VOCABULARIO PERSONALIZADO
export function saveVocabularyWord(word: string) {
  const cleanWord = word.trim()
  if (!cleanWord) return Promise.reject(new Error('Palabra vacía.'))

  return saveUniqueRecord<VocabularyRecord>(
    'vocabulary',
    { word: cleanWord, createdAt: Date.now() },
    'word'
  )
}

export function getVocabulary() {
  return getAllRecords<VocabularyRecord>('vocabulary')
}

// ELIMINACIÓN INDIVIDUAL
export function removeMessage(id: number) {
  return deleteRecord('messages', id)
}

export function removeFavorite(id: number) {
  return deleteRecord('favorites', id)
}

export function removeHistory(id: number) {
  return deleteRecord('history', id)
}

export function removeVocabularyWord(id: number) {
  return deleteRecord('vocabulary', id)
}

// LIMPIAR HISTORIAL
export async function clearHistory(): Promise<void> {
  const db = await openDatabase()

  return new Promise((resolve, reject) => {
    const transaction = db.transaction('history', 'readwrite')

    transaction.objectStore('history').clear()

    transaction.oncomplete = () => resolve()
    transaction.onerror = () => reject(transaction.error)
    transaction.onabort = () => reject(transaction.error)
  })
}

