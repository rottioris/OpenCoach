const SYSTEM_PROMPT = 'Solo elige identificadores del catálogo. Responde en JSON.'
export function chatCompletionsSpec(
  id,
  { maxTokensField = 'max_completion_tokens', temperature = null, versionlessFallback = false } = {},
) {
  return {
    id,
    versionlessFallback,
    path: () => '/v1/chat/completions',
    modelsPath: '/v1/models',
    headers: (key) => (key ? { authorization: 'Bearer ' + key } : {}),
    // The rules ride in the system message, byte-identical for every job of a task, so a
    // llama.cpp/Ollama endpoint can reuse its KV prefix cache and only ever re-processes the
    // payload. A schema, when given, turns JSON mode into grammar-constrained decoding —
    // the answer cannot leave the shape, which is most of what the repair round used to fix.
    body: ({ model, prompt, system, schema, maxTokens }) => ({
      model,
      messages: [
        { role: 'system', content: system ? SYSTEM_PROMPT + '\n\n' + system : SYSTEM_PROMPT },
        { role: 'user', content: prompt },
      ],
      ...(temperature != null ? { temperature } : {}),
      response_format: schema
        ? { type: 'json_schema', json_schema: { name: 'coach_answer', schema } }
        : { type: 'json_object' },
      [maxTokensField]: maxTokens,
    }),
    readText: (data) => {
      const choice = (data.choices || [])[0]
      if (!choice) return { error: 'the answer had no choices' }
      const content = choice.message && choice.message.content
      const text =
        typeof content === 'string'
          ? content
          : Array.isArray(content)
            ? content.map((p) => p.text || '').join('')
            : ''
      return { text, truncated: choice.finish_reason === 'length' }
    },
    readModels: (data) => {
      const ids = (data.data || data.models || [])
        .map((m) => (typeof m === 'string' ? m : m.id || m.name))
        .filter(Boolean)
      return ids
    },
  }
}
