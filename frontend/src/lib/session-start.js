// openGym · buildSessionEntries. Todas las filas parten del objetivo, sin progresión automática.
export function buildSessionEntries(st, r) {
  return (r ? r.ex : []).map((cfg) => ({
    id: cfg.id,
    target: cfg,
    noProg: true,
    plan: null,
    sets: Array.from({ length: cfg.sets }, () =>
      cfg.unit === 's'
        ? { sec: cfg.dose, done: false, mode: 'time' }
        : { w: cfg.kg, r: cfg.dose, done: false, mode: 'reps' },
    ),
  }))
}
