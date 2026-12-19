// Europe PMC · resumen consultado 2026-12-19. Fichas originales.
export const evidence = [
  [
    '21694556',
    'Garber CE y cols. · 2011',
    'ACSM · Quantity and quality of exercise for developing and maintaining fitness',
    'En adultos aparentemente sanos, el documento trata la fuerza, la flexibilidad y el entrenamiento neuromotor. Orienta la selección de temas. No valida estas dosis ni una indicación individual.',
  ],
  [
    '27707738',
    'Slade SC y cols. · 2016',
    'Consensus on Exercise Reporting Template (CERT)',
    'Marco para describir una intervención de forma reproducible. Registrar material, ejecución y ajustes permite comparar sesiones. No establece eficacia.',
  ],
  [
    '40644081',
    'Rode D y cols. · 2025',
    'Accuracy of Imus and Monocular Human Pose Estimation at Measuring Elbow Flexion',
    'En flexión de codo, la orientación influye en la estimación monocular. No extrapolar a otras articulaciones ni a nuestra medición manual.',
  ],
  [
    '36731908',
    'Kotsifaki R y cols. · 2023',
    'Aspetar clinical practice guideline on rehabilitation after anterior cruciate ligament reconstruction',
    'Tras reconstrucción de LCA, la guía señala incertidumbre sobre criterios de progresión. No extrapolar al manejo conservador ni autorizar el retorno.',
  ],
  [
    '39401870',
    'Neal BS y cols. · 2024',
    'Best practice guide for patellofemoral pain',
    'La guía aborda educación y ejercicio individualizado en dolor patelofemoral evaluado. No identifica la causa de otros dolores de rodilla.',
  ],
  [
    '40165544',
    'Desmeules F y cols. · 2025',
    'Rotator Cuff Tendinopathy Diagnosis, Nonsurgical Medical Care, and Rehabilitation',
    'La guía analiza atención no quirúrgica de adultos con tendinopatía del manguito rotador. No determina el diagnóstico ni el ejercicio apropiado ante dolor de hombro.',
  ],
]
const words = (text) =>
  text
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .split(/[^a-z0-9]+/)
    .filter(
      (x) =>
        x.length >= 3 &&
        !['los', 'las', 'una', 'para', 'como', 'que', 'con', 'del', 'por', 'sobre'].includes(x),
    )
export function findReferences(text) {
  const terms = [...new Set(words(text))]
  if (!text.trim()) return evidence
  return evidence
    .map((row) => {
      const found = new Set(words(row.join(' ')))
      return { row, score: terms.filter((t) => found.has(t)).length }
    })
    .filter((x) => x.score > 0)
    .sort((a, b) => b.score - a.score)
    .map((x) => x.row)
}
