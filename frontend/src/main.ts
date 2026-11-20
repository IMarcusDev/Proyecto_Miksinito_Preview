import '@fontsource/cinzel/600.css'
import '@fontsource/cinzel/700.css'
import '@fontsource-variable/inter'
import './assets/estilos/base.css'

import { createPinia } from 'pinia'
import { createApp } from 'vue'

import App from './App.vue'
import router from './router'
import { useSesionStore } from './stores/sesion'

const app = createApp(App)

app.use(createPinia())
useSesionStore().restaurar()
app.use(router)

app.mount('#app')
