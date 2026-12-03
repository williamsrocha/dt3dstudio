// Testa a leitura do código do MakerWorld (mk.js). Como rodar: node --test tests/mk.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { lerMK, linkMK } from '../mk.js';

test('link completo do MakerWorld: pega modelo e perfil', () => {
  assert.deepEqual(lerMK('https://makerworld.com/pt/models/3165354-our-lady-of-the-rosary#profileId-3577775'),
    { mk: '3165354', mkPerfil: '3577775' });
  assert.deepEqual(lerMK('  makerworld.com/en/models/123456  '), { mk: '123456' });
  assert.deepEqual(lerMK('https://makerworld.com/pt/models/987?from=search#profileId-55'), { mk: '987', mkPerfil: '55' });
});

test('só o número, ou "MK número"', () => {
  assert.deepEqual(lerMK('3165354'), { mk: '3165354' });
  assert.deepEqual(lerMK('MK 3165354'), { mk: '3165354' });
  assert.deepEqual(lerMK('mk3165354'), { mk: '3165354' });
});

test('vazio vira {} e texto sem código vira null', () => {
  assert.deepEqual(lerMK(''), {});
  assert.deepEqual(lerMK('   '), {});
  assert.deepEqual(lerMK(null), {});
  assert.equal(lerMK('chaveiro'), null);
  assert.equal(lerMK('https://makerworld.com/pt/@usuario'), null);
  assert.equal(lerMK('12 34'), null);
  assert.equal(lerMK('1234567890123'), null);              // grande demais
});

test('link montado a partir do que foi guardado', () => {
  assert.equal(linkMK({ mk: '3165354', mkPerfil: '3577775' }), 'https://makerworld.com/pt/models/3165354#profileId-3577775');
  assert.equal(linkMK({ mk: '3165354' }), 'https://makerworld.com/pt/models/3165354');
  assert.equal(linkMK({}), '');
  assert.equal(linkMK({ mk: '"><script>' }), '');           // nada estranho vira link
  assert.equal(linkMK({ mk: '1', mkPerfil: 'x' }), 'https://makerworld.com/pt/models/1');
});
