import { defineStore } from 'pinia'
import axios from 'axios'

const api = axios.create({
    baseURL: '/api/v1',
    headers: { 'Content-Type': 'application/json' },
})

export const useAppStore = defineStore('app', {
    state: () => ({
        documents: [],
        totalDocuments: 0,
        currentPage: 1,
        pageSize: 20,
        loading: false,
        error: null,
        wsConnections: {},
        _api: api,
    }),

    getters: {
        api: (state) => state._api,
    },

    actions: {
        async uploadFile(file) {
            const formData = new FormData()
            formData.append('file', file)
            const { data } = await api.post('/documents/upload', formData, {
                headers: { 'Content-Type': 'multipart/form-data' },
            })
            return data
        },

        async uploadMultiple(files) {
            const formData = new FormData()
            files.forEach(f => formData.append('files', f))
            const { data } = await api.post('/documents/upload/batch', formData, {
                headers: { 'Content-Type': 'multipart/form-data' },
            })
            return data
        },

        async extractText(documentId) {
            const { data } = await api.post(`/documents/${documentId}/extract`)
            return data
        },

        async processDocument(documentId, prompt, provider = null, model = null) {
            const { data } = await api.post('/processing/process', {
                document_id: documentId,
                prompt,
                provider,
                model,
            })
            return data
        },

        async batchProcess(documentIds, prompt, provider = null, model = null) {
            const { data } = await api.post('/processing/batch', {
                document_ids: documentIds,
                prompt,
                provider,
                model,
            })
            return data
        },

        async fetchDocuments(page = 1, status = null) {
            this.loading = true
            try {
                const params = { page, page_size: this.pageSize }
                if (status) params.status = status
                const { data } = await api.get('/documents', { params })
                this.documents = data.items
                this.totalDocuments = data.total
                this.currentPage = data.page
            } catch (e) {
                this.error = e.response?.data?.detail || 'Failed to fetch documents'
            } finally {
                this.loading = false
            }
        },

        async searchDocuments(query, filters = {}) {
            const params = { query, ...filters }
            const { data } = await api.get('/search', { params })
            return data
        },

        connectWebSocket(taskId) {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
            const host = window.location.host
            const ws = new WebSocket(`${protocol}//${host}/ws/${taskId}`)

            ws.onmessage = (event) => {
                const msg = JSON.parse(event.data)
                this.wsConnections[taskId] = msg
            }

            ws.onclose = () => delete this.wsConnections[taskId]
            return ws
        },
    },
})
