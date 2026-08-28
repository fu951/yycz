import { createPinia } from 'pinia'
import { createApp } from 'vue'

import App from './App.vue'
import router from './router'
import '@/style/tokens.css'
import '@/style/glass.css'
import '@/style/global.css'
import '@/style/ms-flat.css'
import '@/style/h5.css'

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.mount('#app')
