// Conventional Commits en español (sección 2.2 de PROMPT_DESARROLLO.md).
export default {
  extends: ['@commitlint/config-conventional'],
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
