<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '@/store/app'

const store = useAppStore()
const router = useRouter()
const files = ref([])
const isDragging = ref(false)
const uploading = ref(false)
const uploadResults = ref([])
const prompt = ref('')
const showBatchProcess = ref(false)
const batchTaskId = ref(null)

const handleDrop = (e) => {
    isDragging.value = false
    const droppedFiles = Array.from(e.dataTransfer.files)
    addFiles(droppedFiles)
}

const handleFileSelect = (e) => {
    addFiles(Array.from(e.target.files))
}

const addFiles = (newFiles) => {
    const allowed = ['.pdf', '.docx', '.txt']
    const valid = newFiles.filter(f => {
        const ext = '.' + f.name.split('.').pop().toLowerCase()
        return allowed.includes(ext)
    })
    files.value.push(...valid)
}

const removeFile = (index) => {
    files.value.splice(index, 1)
}

const formatSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B'
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

const uploadFiles = async () => {
    if (!files.value.length) return
    uploading.value = true
    uploadResults.value = []

    for (const file of files.value) {
        try {
            const result = await store.uploadFile(file)
            uploadResults.value.push({ filename: file.name, status: 'uploaded', id: result.id })
        } catch (e) {
            uploadResults.value.push({ filename: file.name, status: 'failed', error: e.message })
        }
    }

    uploading.value = false
    showBatchProcess.value = true
}

const extractAndProcess = async () => {
    const uploaded = uploadResults.value.filter(r => r.status === 'uploaded')
    if (!uploaded.length || !prompt.value) return

    for (const doc of uploaded) {
        try {
            await store.extractText(doc.id)
        } catch (e) {
            console.error('Extract failed:', doc.id, e)
        }
    }

    const ids = uploaded.map(d => d.id)
    try {
        const result = await store.batchProcess(ids, prompt.value)
        batchTaskId.value = result.task_id
        const ws = store.connectWebSocket(result.task_id)
        ws.onmessage = (event) => {
            const msg = JSON.parse(event.data)
            if (msg.status === 'SUCCESS') {
                setTimeout(() => router.push('/history'), 1500)
            }
        }
    } catch (e) {
        console.error('Batch process failed:', e)
    }
}
</script>

<template>
    <div>
        <h1 class="text-2xl font-bold text-gray-900 mb-6">Upload Documents</h1>

        <div
            class="border-2 border-dashed rounded-xl p-12 text-center transition-colors cursor-pointer"
            :class="isDragging ? 'border-primary-500 bg-primary-50' : 'border-gray-300 hover:border-gray-400'"
            @dragenter.prevent="isDragging = true"
            @dragover.prevent="isDragging = true"
            @dragleave.prevent="isDragging = false"
            @drop.prevent="handleDrop"
        >
            <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
            <p class="mt-4 text-sm text-gray-600">Drag & drop files here, or click to browse</p>
            <p class="text-xs text-gray-400 mt-1">PDF, DOCX, TXT (max 25MB each)</p>
            <input type="file" multiple accept=".pdf,.docx,.txt" class="hidden" @change="handleFileSelect" />
        </div>

        <div v-if="files.length" class="mt-6 card">
            <h2 class="text-lg font-semibold mb-4">Selected Files ({{ files.length }})</h2>
            <ul class="divide-y divide-gray-200">
                <li v-for="(file, i) in files" :key="i" class="py-3 flex justify-between items-center">
                    <div>
                        <p class="text-sm font-medium text-gray-900">{{ file.name }}</p>
                        <p class="text-xs text-gray-500">{{ formatSize(file.size) }}</p>
                    </div>
                    <button @click="removeFile(i)" class="text-red-500 hover:text-red-700 text-sm">Remove</button>
                </li>
            </ul>
            <button @click="uploadFiles" :disabled="uploading" class="btn-primary mt-4">
                {{ uploading ? 'Uploading...' : `Upload ${files.length} File(s)` }}
            </button>
        </div>

        <div v-if="uploadResults.length" class="mt-6 card">
            <h2 class="text-lg font-semibold mb-4">Upload Results</h2>
            <ul class="divide-y divide-gray-200">
                <li v-for="r in uploadResults" :key="r.filename" class="py-2 flex items-center space-x-2">
                    <span :class="r.status === 'uploaded' ? 'text-green-500' : 'text-red-500'" class="text-lg">&#9679;</span>
                    <span class="text-sm">{{ r.filename }} &mdash; {{ r.status }}</span>
                </li>
            </ul>

            <div v-if="showBatchProcess" class="mt-6">
                <label class="label">AI Processing Prompt</label>
                <textarea v-model="prompt" rows="3" class="input mb-4" placeholder="e.g., Summarize this document, Extract key data points, Classify the document type..."></textarea>
                <button @click="extractAndProcess" :disabled="!prompt" class="btn-primary">
                    Extract & Process All with AI
                </button>
            </div>
        </div>
    </div>
</template>
