<script setup>
import { RouterView } from 'vue-router'
</script>

<template>
    <div class="min-h-screen flex flex-col">
        <header class="bg-white border-b border-gray-200 shadow-sm">
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div class="flex justify-between items-center h-16">
                    <router-link to="/" class="flex items-center space-x-2">
                        <div class="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
                            <span class="text-white font-bold text-sm">AI</span>
                        </div>
                        <span class="text-lg font-bold text-gray-900">Doc Processor</span>
                    </router-link>
                    <nav class="flex space-x-4">
                        <router-link to="/" class="text-sm text-gray-600 hover:text-gray-900 px-3 py-2 rounded-md hover:bg-gray-50">Upload</router-link>
                        <router-link to="/history" class="text-sm text-gray-600 hover:text-gray-900 px-3 py-2 rounded-md hover:bg-gray-50">History</router-link>
                    </nav>
                </div>
            </div>
        </header>

        <main class="flex-1">
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                <RouterView />
            </div>
        </main>

        <footer class="bg-white border-t border-gray-200 py-4">
            <div class="max-w-7xl mx-auto px-4 text-center text-sm text-gray-500">
                AI Document Processor &mdash; Built with FastAPI + Vue.js
            </div>
        </footer>
    </div>
</template>
