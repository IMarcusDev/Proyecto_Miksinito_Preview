import { config, RouterLinkStub } from '@vue/test-utils'
import { vi } from 'vitest'

// Los componentes se prueban aislados del router real.
config.global.stubs = { RouterLink: RouterLinkStub }

// jsdom no implementa el desplazamiento de la ventana (scrollBehavior del router).
window.scrollTo = vi.fn() as unknown as typeof window.scrollTo
