# Frontend: SPA Vue 3

Vue 3 + TypeScript estricto + Pinia + Vue Router + Axios. Pantallas J01-J09 y A01-A04 del
prototipo (`docs/prototipo/`). La SPA **solo** habla con el API Gateway (`/api`) y no contiene
lógica de negocio (RNF-03).

| Carpeta | Contenido |
|---|---|
| `src/views/` | Una vista por pantalla del prototipo. |
| `src/components/` | Componentes de presentación sin llamadas HTTP (`base/`, `marca/`, `layout/`, ...). |
| `src/stores/` | Estado con Pinia (sesión, saldo, límites, juego actual). |
| `src/services/` | Único lugar con llamadas a la API (`http.ts`). |
| `src/composables/` | Lógica reutilizable de interfaz. |
| `src/router/` | Rutas y guardias por rol y estado de cuenta. |
| `src/types/` | Tipos de las respuestas de la API. |
| `src/assets/estilos/` | Tokens del sistema de diseño (`tokens.css`) y estilos base. |

## Comandos

```bash
npm ci
npm run dev            # http://localhost:5173 (reenvía /api a VITE_PROXY_API o :8000)
npm run test:unit -- --run --coverage
npm run lint:check && npm run type-check && npm run format:check
npm run build
```

> **Windows:** si la ruta del repositorio contiene `&` (p. ej. `Construccion&Evol`), los
> scripts de npm fallan por cmd.exe. Ejecuta las herramientas con `node`
> (`node node_modules/vitest/vitest.mjs run`) o usa `subst X: <ruta>`.
