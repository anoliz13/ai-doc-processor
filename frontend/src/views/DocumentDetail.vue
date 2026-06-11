<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/store/app'

const route = useRoute()
const store = useAppStore()
const document = ref(null)
const extractedText = ref('')
const processingResults = ref([])
const prompt = ref('')
const processing = ref(false)
const extracting = ref(false)

onMounted(async () => {
    const { data } = await store.api.get(`/documents/${route.params.id}`)
    document.value = data

    const { data: results } = await store.api.get(`/processing/results/${route.params.id}`)
    processingResults.value = results
})

const extract = async () => {
    extracting.value = true
    try {
        const result = await store.extractText(route.params.id)
        extractedText.value = result.extracted_text
        document.value.status = 'completed'
    } finally {
        extracting.value = false
    }
}

const process = async () => {
    if (!prompt.value) return
    processing.value = true
    try {
        const result = await store.processDocument(route.params.id, prompt.value)
        processingResults.value.unshift(result)
        prompt.value = ''
    } finally {
        processing.value = false
    }
}
</script>

<template>
    <div v-if="document">
        <div class="flex items-center space-x-3 mb-6">
            <router-link to="/history" class="text-gray-500 hover:text-gray-700">&larr; Back</router-link>
            <h1 class="text-2xl font-bold text-gray-900">{{ document.original_filename }}</h1>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div class="lg:col-span-2 space-y-6">
                <div class="card">
                    <h2 class="text-lg font-semibold mb-4">Extracted Text</h2>
                    <div v-if="!document.extracted_text && !extractedText">
                        <button @click="extract" :disabled="extracting" class="btn-primary">
                            {{ extracting ? 'Extracting...' : 'Extract Text' }}
                        </button>
                    </div>
                    <pre v-else class="text-sm text-gray-700 whitespace-pre-wrap max-h-96 overflow-y-auto bg-gray-50 p-4 rounded-lg">{{ extractedText || document.extracted_text }}</pre>
                </div>

                <div class="card">
                    <h2 class="text-lg font-semibold mb-4">AI Processing</h2>
                    <div class="mb-4">
                        <label class="label">Prompt</label>
                        <textarea v-model="prompt" rows="2" class="input" placeholder="e.g., Summarize this document, Extract all dates and amounts, Classify the document type..."></textarea>
                    </div>
                    <button @click="process" :disabled="processing || !prompt" class="btn-primary">
                        {{ processing ? 'Processing...' : 'Process with AI' }}
                    </button>

                    <div v-if="processingResults.length" class="mt-6 space-y-4">
                        <h3 class="font-medium text-gray-900">Processing History</h3>
                        <div v-for="r in processingResults" :key="r.id" class="border border-gray-200 rounded-lg p-4">
                            <div class="flex justify-between items-start mb-2">
                                <span class="text-xs font-medium text-primary-600 bg-primary-50 px-2 py-1 rounded">{{ r.provider }} / {{ r.model }}</span>
                                <span class="text-xs text-gray-500">{{ new Date(r.created_at).toLocaleString() }}</span>
                            </div>
                            <p class="text-xs text-gray-500 mb-2">Prompt: {{ r.prompt_template }}</p>
                            <p class="text-sm text-gray-700 whitespace-pre-wrap">{{ r.processed_text }}</p>
                            <div v-if="r.tokens_used" class="mt-2 text-xs text-gray-400">Tokens used: {{ r.tokens_used }}</div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="space-y-6">
                <div class="card">
                    <h2 class="text-lg font-semibold mb-4">Details</h2>
                    <dl class="space-y-3 text-sm">
                        <div class="flex justify-between"><dt class="text-gray-500">Status</dt><dd><span class="px-2 py-0.5 text-xs font-medium rounded-full" :class="document.status === 'completed' ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'">{{ document.status }}</span></dd></div>
                        <div class="flex justify-between"><dt class="text-gray-500">Type</dt><dd class="text-gray-900">{{ document.content_type?.toUpperCase() }}</dd></div>
                        <div class="flex justify-between"><dt class="text-gray-500">Size</dt><dd class="text-gray-900">{{ (document.file_size / 1024).toFixed(1) }} KB</dd></div>
                        <div v-if="document.page_count" class="flex justify-between"><dt class="text-gray-500">Pages</dt><dd class="text-gray-900">{{ document.page_count }}</dd></div>
                        <div class="flex justify-between"><dt class="text-gray-500">Uploaded</dt><dd class="text-gray-900">{{ new Date(document.created_at).toLocaleDateString() }}</dd></div>
                    </dl>
                </div>
            </div>
        </div>
    </div>
    <div v-else class="text-center py-12 text-gray-500">Loading document...</div>
</template>
