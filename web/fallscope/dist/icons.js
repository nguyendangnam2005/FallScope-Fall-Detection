const strokes = {
  scan:'M8 3H5a2 2 0 0 0-2 2v3m13-5h3a2 2 0 0 1 2 2v3M3 16v3a2 2 0 0 0 2 2h3m8 0h3a2 2 0 0 0 2-2v-3M3 12h18',
  layers:'m12 2 10 5-10 5L2 7ZM2 12l10 5 10-5M2 17l10 5 10-5',
  clock:'M3 5v5h5M3.4 10a9 9 0 1 1 1.4 7M12 7v5l3 2',
  help:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M9.4 9a2.7 2.7 0 1 1 4.3 2.2c-1.2.7-1.7 1.2-1.7 2.3M12 17h.01',
  moon:'M20.9 13.2A9 9 0 0 1 10.8 3a9 9 0 1 0 10.1 10.2Z',
  sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
  video:'M4 5.5h10a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-9a2 2 0 0 1 2-2ZM16 10l5-3q1-.6 1 .6v8.8q0 1.2-1 .6l-5-3',
  play:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M10 8l6 4-6 4Z',
  replace:'M20 8a9 9 0 0 0-16 1m12-1h5V3M4 16a9 9 0 0 0 16-1M8 16H3v5',
  upload:'M12 16V3m-5 5 5-5 5 5M4 15v4q0 2 2 2h12q2 0 2-2v-4',
  download:'M12 3v13m-5-5 5 5 5-5M4 15v4q0 2 2 2h12q2 0 2-2v-4',
  trash:'M3 6h18M9 6V4q0-1 1-1h4q1 0 1 1v2M5 6l1 14q0 1 2 1h8q2 0 2-1l1-14m-9 4v7m4-7v7',
  film:'M4 3h16q1 0 1 1v16q0 1-1 1H4q-1 0-1-1V4q0-1 1-1ZM7 3v18M17 3v18M3 8h4m10 0h4M3 16h4m10 0h4M3 12h18',
  shield:'M12 2c2 2 6 3 9 4v5c0 5-3.8 8.6-9 11-5.2-2.4-9-6-9-11V6c3-1 7-2 9-4Zm-4 10 3 3 5-6',
  cpu:'M7 5h10q2 0 2 2v10q0 2-2 2H7q-2 0-2-2V7q0-2 2-2ZM9 9h6v6H9ZM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3',
  loader:'M22 12a10 10 0 1 1-10-10',
  close:'m6 6 12 12M6 18 18 6',
  pulse:'M2 12h5l3-9 4 18 3-9h5',
  net:'M12 8v4M5 16v-4h14v4M9 3h6v5H9ZM2 16h6v5H2Zm14 0h6v5h-6Z',
  box:'m12 2 9 5v10l-9 5-9-5V7ZM3 7l9 5 9-5m-9 5v10M7.5 4.5l9 5',
  branches:'M5 3v10a5 5 0 0 0 5 5h3M5 21v-4a5 5 0 0 1 5-5h3a5 5 0 0 0 5-5V3m-3 3 3-3 3 3m-6 9 3 3-3 3',
  waves:'M3 10v4m4-9v14m5-17v20m5-15v10m4-7v4',
  chart:'M4 3v17h17M9 15v-4m5 4V5m5 10V9'
}
export function icon(k) {
  return '<i aria-hidden="true"><svg viewBox="0 0 24 24"><path d="'+strokes[k]+'"/></svg></i>'
}
document.querySelectorAll('i[data-icon]').forEach(el=>el.outerHTML=icon(el.dataset.icon))
