// Testa o gerador de Pix Copia e Cola (pix.js). Como rodar: node --test tests/pix.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { crc16, limparTexto, pixCopiaECola, faltaParaPix } from '../pix.js';

// Lê o código campo a campo (ID + tamanho + valor), como o app do banco faz.
function ler(txt) {
  const r = {};
  for (let i = 0; i < txt.length;) {
    const id = txt.slice(i, i + 2), n = Number(txt.slice(i + 2, i + 4));
    r[id] = txt.slice(i + 4, i + 4 + n); i += 4 + n;
  }
  return r;
}

test('CRC16: valor de referência do algoritmo (CCITT-FALSE de "123456789" = 29B1)', () => {
  assert.equal(crc16('123456789'), '29B1');
});

test('CRC16: exemplo do manual do BR Code do Banco Central', () => {
  const corpo = '00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-4266554400005204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***6304';
  assert.equal(crc16(corpo), '1D3D');
});

test('código completo: campos certos, valor com 2 casas e CRC válido', () => {
  const codigo = pixCopiaECola({ chave: 'f2ed92c9-112e-4def-abcc-8dfe3862dd40', nome: 'Fulano de Tal', cidade: 'Campinas', valor: 13, txid: 'pedido-abc123' });
  const c = ler(codigo);
  assert.equal(c['00'], '01');
  assert.deepEqual(ler(c['26']), { '00': 'br.gov.bcb.pix', '01': 'f2ed92c9-112e-4def-abcc-8dfe3862dd40' });
  assert.equal(c['52'], '0000');
  assert.equal(c['53'], '986');
  assert.equal(c['54'], '13.00');
  assert.equal(c['58'], 'BR');
  assert.equal(c['59'], 'FULANO DE TAL');
  assert.equal(c['60'], 'CAMPINAS');
  assert.deepEqual(ler(c['62']), { '05': 'pedidoabc123' });
  assert.equal(codigo.slice(-4), crc16(codigo.slice(0, -4)));
});

test('nome e cidade: sem acento, maiúsculas e no tamanho máximo', () => {
  assert.equal(limparTexto('  José Conceição  ', 25), 'JOSE CONCEICAO');
  assert.equal(limparTexto('São João da Boa Vista', 15), 'SAO JOAO DA BOA');
  assert.equal(limparTexto('Ação!@#', 25), 'ACAO');
});

test('centavos e valores com casas quebradas', () => {
  assert.equal(ler(pixCopiaECola({ chave: 'x', nome: 'A', cidade: 'B', valor: 4.5 }))['54'], '4.50');
  assert.equal(ler(pixCopiaECola({ chave: 'x', nome: 'A', cidade: 'B', valor: 10.005 }))['54'], '10.01');
});

test('sem valor: campo 54 não entra; sem txid: usa ***', () => {
  const c = ler(pixCopiaECola({ chave: 'x', nome: 'A', cidade: 'B', valor: 0 }));
  assert.equal(c['54'], undefined);
  assert.deepEqual(ler(c['62']), { '05': '***' });
});

test('avisa o que falta nos Ajustes', () => {
  assert.deepEqual(faltaParaPix({ chave: '', nome: '', cidade: '' }), ['a chave Pix', 'o nome do recebedor', 'a cidade']);
  assert.deepEqual(faltaParaPix({ chave: 'x', nome: 'Davi', cidade: 'Campinas' }), []);
});
