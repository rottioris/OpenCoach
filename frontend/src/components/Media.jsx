import { catalog } from '../lib/plan.js'
// Esquemas originales. Coordenadas de cabeza, cadera, rodillas y manos en plano frontal o lateral.
function Figure({ id, end }) {
  const h = id === 'heel' && end ? -6 : 0,
    bend = ['elbow', 'curl'].includes(id) && end
  const up = id === 'raise' && end,
    step = id === 'march' && end,
    front = id === 'reach'
  const band = id === 'open'
  const arms = front
    ? end
      ? 'M50 39 L72 42 93 42'
      : 'M50 39 L55 60 58 78'
    : band
      ? end
        ? 'M5 41 L27 40 40 39 M60 39 L73 40 95 41'
        : 'M38 47 L31 50 40 39 M60 39 L69 50 62 47'
      : up
        ? 'M5 43 L25 41 40 39 M60 39 L75 41 95 43'
        : bend
          ? 'M40 39 L34 58 25 39 M60 39 L66 58 75 39'
          : 'M40 39 L34 58 31 76 M60 39 L66 58 69 76'
  return (
    <g transform={'translate(0 ' + h + ')'} strokeLinecap="round" strokeLinejoin="round">
      <path
        d={
          step ? 'M45 70 L23 73 23 95 M55 70 L58 91 60 113' : 'M45 70 L42 91 40 113 M55 70 L58 91 60 113'
        }
        fill="none"
        stroke="#184844"
        strokeWidth="11"
      />
      <path
        d={step ? 'M22 96h-6 M59 115h8' : h ? 'M40 113l-7 6 M60 113l7 6' : 'M40 115h-7 M60 115h7'}
        stroke="#142f32"
        strokeWidth="6"
      />
      <path d="M39 37 Q50 31 61 37 L59 70 H41Z" fill="#287e6b" stroke="#287e6b" strokeWidth="6" />
      <circle cx="50" cy="20" r="11" fill="#c47a4d" />
      <path d="M39 21 Q34 4 54 8 Q62 9 61 16L46 15Z" fill="#123c39" />
      <path d={arms} stroke="#cb7647" strokeWidth="8" fill="none" />
      {band && <path d={end ? 'M5 41H95' : 'M38 47H62'} stroke="#973e13" strokeWidth="3" />}
      {id === 'curl' && (
        <path
          d={end ? 'M25 39L40 116H60L75 39' : 'M31 76L40 116H60L69 76'}
          fill="none"
          stroke="#913912"
          strokeWidth="2"
        />
      )}
    </g>
  )
}
export default function Media({ id }) {
  return (
    <figure>
      <svg viewBox="0 0 260 134" aria-label={'Inicio y final de ' + catalog[id][0]} role="img">
        <path d="M12 121H248" stroke="#a7c9bb" />
        <g transform="translate(8 0)">
          <Figure id={id} />
        </g>
        <path d="M119 63h22l-8-8m8 8-8 8" stroke="#307563" strokeWidth="3" fill="none" />
        <g transform="translate(152 0)">
          <Figure id={id} end />
        </g>
      </svg>
      <figcaption>{catalog[id][1]}</figcaption>
    </figure>
  )
}
