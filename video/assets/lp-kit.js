/* Lowkey Pandai shared drawing kit: flat SVG props used by every scene.
   Pure string builders (deterministic); scenes inject them synchronously before
   building their timelines. */
(function () {
  const LIME = "#d6f720";
  const NAVY = "#0b0b14";

  function wheel(cls, cx, cy) {
    let spokes = "";
    for (let i = 0; i < 5; i++) {
      const a = (i * 72 * Math.PI) / 180;
      spokes += `<line x1="0" y1="0" x2="${(22 * Math.cos(a)).toFixed(1)}" y2="${(22 * Math.sin(a)).toFixed(1)}" stroke="#7d8291" stroke-width="7" stroke-linecap="round"/>`;
    }
    return `<g transform="translate(${cx} ${cy})"><g class="${cls}">
      <circle r="46" fill="#14151d"/>
      <circle r="44" fill="none" stroke="#2a2c38" stroke-width="5"/>
      <circle r="28" fill="#c9ccd6"/>
      ${spokes}
      <circle r="8" fill="#5b6070"/>
    </g></g>`;
  }

  /* car({ body, stripe, id, lights }) -> 620x280 side-view car facing right */
  function car(o) {
    o = o || {};
    const body = o.body || "#f4f5f8";
    const id = o.id || "car";
    const stripe = o.stripe
      ? `<path d="M62 178 L588 178 L588 192 L62 192 Z" fill="${LIME}"/>
         <text x="250" y="170" font-family="LP Poppins, sans-serif" font-weight="900" font-style="italic" font-size="26" fill="${NAVY}" opacity="0.85">HYBRID</text>`
      : "";
    const tail = o.brakeGlow
      ? `<ellipse class="${id}-tailglow" cx="36" cy="160" rx="38" ry="22" fill="#ff3b3b" opacity="0.55"/>`
      : "";
    return `<svg viewBox="0 0 620 280" width="100%" height="100%" overflow="visible" xmlns="http://www.w3.org/2000/svg">
      <ellipse cx="320" cy="262" rx="290" ry="14" fill="#000" opacity="0.45"/>
      ${tail}
      <path d="M30 200 C30 170 40 150 70 145 L160 132 C190 95 225 70 270 62 L380 60 C420 62 450 85 480 120 L560 132 C590 137 600 160 600 185 L600 205 C600 212 594 216 586 216 L44 216 C36 216 30 210 30 200 Z" fill="${body}"/>
      <path d="M185 132 C210 102 238 84 272 80 L322 80 L322 132 Z" fill="#1b1d29"/>
      <path d="M338 80 L378 80 C405 82 428 100 452 132 L338 132 Z" fill="#1b1d29"/>
      <path d="M330 140 L330 205" stroke="rgba(0,0,0,0.18)" stroke-width="4"/>
      <rect x="352" y="150" width="34" height="7" rx="3.5" fill="rgba(0,0,0,0.25)"/>
      ${stripe}
      <ellipse cx="588" cy="160" rx="13" ry="9" fill="#fff8c4"/>
      <rect x="30" y="152" width="14" height="18" rx="4" fill="#ff4b4b"/>
      <circle cx="165" cy="212" r="56" fill="${NAVY}"/>
      <circle cx="480" cy="212" r="56" fill="${NAVY}"/>
      ${wheel(id + "-wheel", 165, 212)}
      ${wheel(id + "-wheel", 480, 212)}
    </svg>`;
  }

  /* battery({ id }) -> vertical battery, fill rect class `${id}-fill` (scaleY from bottom) */
  function battery(o) {
    o = o || {};
    const id = o.id || "bat";
    return `<svg viewBox="0 0 140 230" width="100%" height="100%" overflow="visible" xmlns="http://www.w3.org/2000/svg">
      <rect x="45" y="4" width="50" height="22" rx="6" fill="#ffffff"/>
      <rect x="8" y="22" width="124" height="202" rx="22" fill="#151622" stroke="#ffffff" stroke-width="9"/>
      <rect class="${id}-fill" x="24" y="38" width="92" height="170" rx="10" fill="${LIME}"/>
      <path class="${id}-bolt" d="M78 62 L48 128 L70 128 L60 178 L96 104 L74 104 Z" fill="${NAVY}"/>
    </svg>`;
  }

  /* motor({ id }) -> electric motor icon */
  function motor(o) {
    o = o || {};
    const id = o.id || "mot";
    return `<svg viewBox="0 0 200 200" width="100%" height="100%" overflow="visible" xmlns="http://www.w3.org/2000/svg">
      <circle class="${id}-ring" cx="100" cy="100" r="88" fill="#151622" stroke="${LIME}" stroke-width="10"/>
      <g class="${id}-rotor">
        <circle cx="100" cy="100" r="54" fill="none" stroke="#3a3d4f" stroke-width="12" stroke-dasharray="20 14"/>
      </g>
      <path d="M108 52 L74 110 L98 110 L88 150 L128 90 L104 90 Z" fill="${LIME}"/>
    </svg>`;
  }

  /* engine({ id }) -> petrol engine block icon */
  function engine(o) {
    o = o || {};
    const id = o.id || "eng";
    return `<svg viewBox="0 0 220 180" width="100%" height="100%" overflow="visible" xmlns="http://www.w3.org/2000/svg">
      <rect x="40" y="16" width="34" height="34" rx="6" fill="#9aa0ae"/>
      <rect x="92" y="16" width="34" height="34" rx="6" fill="#9aa0ae"/>
      <rect x="144" y="16" width="34" height="34" rx="6" fill="#9aa0ae"/>
      <rect x="20" y="44" width="180" height="104" rx="18" fill="#c9ccd6"/>
      <rect x="2" y="78" width="26" height="40" rx="6" fill="#9aa0ae"/>
      <rect x="192" y="78" width="26" height="40" rx="6" fill="#9aa0ae"/>
      <circle class="${id}-eye1" cx="82" cy="96" r="10" fill="${NAVY}"/>
      <circle class="${id}-eye2" cx="138" cy="96" r="10" fill="${NAVY}"/>
      <path class="${id}-lid1" d="M68 96 Q82 108 96 96" stroke="${NAVY}" stroke-width="7" fill="none" stroke-linecap="round" opacity="0"/>
      <path class="${id}-lid2" d="M124 96 Q138 108 152 96" stroke="${NAVY}" stroke-width="7" fill="none" stroke-linecap="round" opacity="0"/>
      <path d="M92 126 Q110 136 128 126" stroke="${NAVY}" stroke-width="6" fill="none" stroke-linecap="round"/>
    </svg>`;
  }

  function bolt(o) {
    o = o || {};
    return `<svg viewBox="0 0 80 120" width="100%" height="100%" overflow="visible" xmlns="http://www.w3.org/2000/svg">
      <path d="M50 2 L6 68 L34 68 L22 118 L74 44 L46 44 Z" fill="${o.fill || LIME}" stroke="${NAVY}" stroke-width="5" stroke-linejoin="round"/>
    </svg>`;
  }

  function skyline() {
    const b = [
      [0, 150, 110], [100, 230, 90], [180, 120, 80], [250, 300, 120], [360, 190, 90],
      [440, 260, 110], [540, 160, 80], [610, 330, 120], [720, 210, 100], [810, 140, 90],
    ];
    let s = "";
    b.forEach(([x, h, w], i) => {
      s += `<rect class="sky-b" x="${x}" y="${340 - h}" width="${w}" height="${h}" rx="6" fill="#1a1c2a"/>`;
      for (let yy = 340 - h + 24; yy < 320; yy += 38) {
        for (let xx = x + 16; xx < x + w - 20; xx += 30) {
          const on = (xx * 7 + yy * 3 + i) % 5 < 2;
          s += `<rect x="${xx}" y="${yy}" width="14" height="18" rx="3" fill="${on ? LIME : "#2a2d40"}" opacity="${on ? 0.9 : 1}"/>`;
        }
      }
    });
    return `<svg viewBox="0 0 900 340" width="100%" height="100%" overflow="visible" xmlns="http://www.w3.org/2000/svg">${s}</svg>`;
  }

  window.LP = { car, battery, motor, engine, bolt, skyline, LIME, NAVY };
})();
