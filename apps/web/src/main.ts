import { createApp } from 'vue'
import { createPinia } from 'pinia'

// @ts-ignore - Vite/TypeScript is missing Vue module declarations.
import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(createPinia())
app.use(router)

app.mount('#app')
