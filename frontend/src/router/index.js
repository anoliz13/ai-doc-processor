import { createRouter, createWebHistory } from 'vue-router'

const routes = [
    { path: '/', name: 'Upload', component: () => import('@/views/UploadView.vue') },
    { path: '/history', name: 'History', component: () => import('@/views/HistoryView.vue') },
    { path: '/documents/:id', name: 'DocumentDetail', component: () => import('@/views/DocumentDetail.vue'), props: true },
]

const router = createRouter({
    history: createWebHistory(),
    routes,
})

export default router
