<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '@/store/app'

const store = useAppStore()
const router = useRouter()
const searchQuery = ref('')
const searchResults = ref([])
const searching = ref(false)
const exportFormat = ref('csv')

onMounted(() => {
    store.fetchDocuments()
})

const search = async () => {
    searching.value = true
    try {
        const results = await store.searchDocuments(searchQuery.value)
        searchResults.value = results.items
    } finally {
        searching.value = false
    }
}

const viewDocument = (id) => {
    router.push(`/documents/${id}`)
}

const exportData = async () => {
    try {
        const token = localStorage.getItem('api_token')
        const response = await fetch(`/api/v1/export`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
            },
            body: JSON.stringify({ format: exportFormat.value }),
        })
        const blob = await response.blob()
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `export.${exportFormat.value}`
        a.click()
        URL.revokeObjectURL(url)
    } catch (e) {
        alert('Export failed')
    }
}

const statusBadge = (status) => {
    const colors = { completed: 'bg-green-100 text-green-800', processing: 'bg-blue-100 text-blue-800', pending: 'bg-yellow-100 text-yellow-800', failed: 'bg-red-100 text-red-800' }
    return colors[status] || 'bg-gray-100 text-gray-800'
}
</script>

<template>
    <div>
        <div class="flex justify-between items-center mb-6">
            <h1 class="text-2xl font-bold text-gray-900">Document History</h1>
            <div class="flex items-center space-x-2">
                <select v-model="exportFormat" class="input w-24">
                    <option value="csv">CSV</option>
                    <option value="json">JSON</option>
                </select>
                <button @click="exportData" class="btn-secondary">Export</button>
            </div>
        </div>

        <div class="card mb-6">
            <div class="flex gap-3">
                <input v-model="searchQuery" @keyup.enter="search" type="text" placeholder="Search by filename, extracted text, or AI results..." class="input flex-1" />
                <button @click="search" :disabled="searching" class="btn-primary">{{ searching ? 'Searching...' : 'Search' }}</button>
            </div>
        </div>

        <div v-if="searchResults.length" class="card mb-6">
            <h2 class="text-lg font-semibold mb-4">Search Results</h2>
            <div class="space-y-3">
                <div v-for="doc in searchResults" :key="doc.id" class="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 cursor-pointer" @click="viewDocument(doc.id)">
                    <div class="flex justify-between items-start">
                        <div>
                            <p class="font-medium text-gray-900">{{ doc.original_filename }}</p>
                            <p class="text-sm text-gray-500 mt-1">{{ doc.content_type?.toUpperCase() }} &middot; {{ new Date(doc.created_at).toLocaleDateString() }}</p>
                            <p v-if="doc.extracted_text" class="text-sm text-gray-600 mt-2 line-clamp-2">{{ doc.extracted_text.substring(0, 200) }}...</p>
                        </div>
                        <span class="px-2 py-1 text-xs font-medium rounded-full" :class="statusBadge(doc.status)">{{ doc.status }}</span>
                    </div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2 class="text-lg font-semibold mb-4">All Documents ({{ store.totalDocuments }})</h2>
            <div v-if="store.loading" class="text-center py-8 text-gray-500">Loading...</div>
            <div v-else-if="!store.documents.length" class="text-center py-8 text-gray-500">No documents yet. Upload some files to get started.</div>
            <div v-else class="space-y-3">
                <div v-for="doc in store.documents" :key="doc.id" class="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 cursor-pointer" @click="viewDocument(doc.id)">
                    <div class="flex justify-between items-center">
                        <div>
                            <p class="font-medium text-gray-900">{{ doc.original_filename }}</p>
                            <p class="text-sm text-gray-500">{{ doc.content_type?.toUpperCase() }} &middot; {{ (doc.file_size / 1024).toFixed(1) }} KB &middot; {{ new Date(doc.created_at).toLocaleString() }}</p>
                        </div>
                        <div class="flex items-center space-x-3">
                            <span v-if="doc.page_count" class="text-xs text-gray-500">{{ doc.page_count }} pages</span>
                            <span class="px-2 py-1 text-xs font-medium rounded-full" :class="statusBadge(doc.status)">{{ doc.status }}</span>
                        </div>
                    </div>
                </div>
            </div>

            <div v-if="store.totalDocuments > store.pageSize" class="mt-4 flex justify-between items-center">
                <span class="text-sm text-gray-600">Page {{ store.currentPage }} of {{ Math.ceil(store.totalDocuments / store.pageSize) }}</span>
                <div class="flex space-x-2">
                    <button v-if="store.currentPage > 1" @click="store.fetchDocuments(store.currentPage - 1)" class="btn-secondary text-sm">Previous</button>
                    <button v-if="store.currentPage * store.pageSize < store.totalDocuments" @click="store.fetchDocuments(store.currentPage + 1)" class="btn-secondary text-sm">Next</button>
                </div>
            </div>
        </div>
    </div>
</template>
