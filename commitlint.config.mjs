// Conventional Commits en español (sección 2.2 de PROMPT_DESARROLLO.md).
export default {
  extends: ['@commitlint/config-conventional'],
  // Mensajes históricos que entran al sincronizar main con dev desde la Iteración 3.
  ignores: [(mensaje) => [
    'Merge dev en test: cierre de la Iteración 0',
    'Merge dev en test',
    'Release v0.0.1: Iteración 0, fundaciones DevOps',
    'Merge dev en test: cierre de la Iteración 1',
    'Release v0.1.0: Iteración 1',
  ].includes(mensaje.trim().split('\n')[0]?.trim())],
  rules: {
    'type-enum': [
      2,
      'always',
      ['feat', 'fix', 'test', 'refactor', 'docs', 'ci', 'build', 'chore', 'perf', 'style'],
    ],
    // El asunto va en español y puede incluir siglas (RN-02, HU-01, J01).
    'subject-case': [0],
    'header-max-length': [2, 'always', 100],
    'body-max-line-length': [1, 'always', 100],
  },
}
