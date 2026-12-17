import { describe, it, expect } from 'vitest'
import { csvCell, toCsv } from './exporters'

describe('export CSV', () => {
  it('échappe les séparateurs et guillemets', () => {
    expect(csvCell('a;b')).toBe('"a;b"')
    expect(csvCell('dit "oui"')).toBe('"dit ""oui"""')
  })
  it('neutralise les formules de tableur', () => {
    expect(csvCell('=SUM(A1)')).toBe("'=SUM(A1)")
    expect(csvCell('-5')).toBe("'-5")
  })
  it('gère null, tableaux et nombres', () => {
    expect(csvCell(null)).toBe('')
    expect(csvCell(['couches', 'alimentation'])).toBe('couches, alimentation')
    expect(csvCell(12.5)).toBe('12.5')
  })
  it('produit un fichier UTF-8 avec BOM et en-têtes', () => {
    const out = toCsv([{ ref: 'LAS-2026-000001', n: 2 }], [{ key: 'ref', label: 'Référence' }, { key: 'n', label: 'Nombre' }])
    expect(out.startsWith('\uFEFFRéférence;Nombre\r\nLAS-2026-000001;2')).toBe(true)
  })
})
