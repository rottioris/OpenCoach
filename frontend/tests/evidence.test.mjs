import test from 'node:test'
import assert from 'node:assert/strict'
import { findReferences } from '../src/lib/evidence.js'
test('Recupera por tema, sin citas inventadas', () => {
  assert.equal(findReferences('flexión de codo')[0][0], '40644081')
  assert.equal(findReferences('fuerza')[0][0], '21694556')
  assert.equal(findReferences('LCA')[0][0], '36731908')
  assert.equal(findReferences('información desconocida').length, 0)
})
