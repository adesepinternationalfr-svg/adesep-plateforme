
export type Col = { key: string; label: string }

/** Échappe une valeur pour CSV (séparateur « ; » attendu par Excel en français). */
export function csvCell(v: unknown): string {
  if (v === null || v === undefined) return ''
  let s = Array.isArray(v) ? v.join(', ') : typeof v === 'object' ? JSON.stringify(v) : String(v)
  // neutralise l'injection de formules dans les tableurs
  if (/^[=+\-@]/.test(s)) s = "'" + s
  if (/[";\n\r]/.test(s)) s = '"' + s.replace(/"/g, '""') + '"'
  return s
}

export function toCsv(rows: Record<string, unknown>[], cols: Col[]): string {
  const head = cols.map(c => csvCell(c.label)).join(';')
  const body = rows.map(r => cols.map(c => csvCell(r[c.key])).join(';'))
  return '\uFEFF' + [head, ...body].join('\r\n')   // BOM UTF-8 pour Excel
}

export function download(name: string, content: BlobPart, type: string) {
  const url = URL.createObjectURL(new Blob([content], { type }))
  const a = document.createElement('a'); a.href = url; a.download = name; a.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export function exportCsv(name: string, rows: Record<string, unknown>[], cols: Col[]) {
  download(name + '.csv', toCsv(rows, cols), 'text/csv;charset=utf-8')
}

export async function exportXlsx(name: string, rows: Record<string, unknown>[], cols: Col[]) {
  const XLSX = await import('xlsx')   // chargé à la demande (allège l'application mobile)
  const data = rows.map(r => Object.fromEntries(cols.map(c => {
    const v = r[c.key]
    return [c.label, Array.isArray(v) ? v.join(', ') : v ?? '']
  })))
  const ws = XLSX.utils.json_to_sheet(data)
  const wb = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(wb, ws, name.slice(0, 31))
  XLSX.writeFile(wb, name + '.xlsx')
}

export function stamp() { return new Date().toISOString().slice(0, 10) }
