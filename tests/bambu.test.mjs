// Testa a leitura dos arquivos do Bambu Studio (bambu.js). Como rodar: node --test tests/bambu.test.mjs
// Os arquivos de teste são montados aqui mesmo (ZIP feito na hora), para não guardar
// arquivos de clientes no repositório público.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { deflateRawSync } from 'node:zlib';
import { lerArquivoBambu, lerMesas, somarMesas, nomeDoArquivo } from '../bambu.js';

// Monta um ZIP com os arquivos dados ({ nome: texto }). comprimir=false grava sem compressão.
function zip(arquivos, comprimir = true) {
  const partes = [], central = []; let pos = 0;
  for (const [nome, texto] of Object.entries(arquivos)) {
    const n = Buffer.from(nome), bruto = Buffer.from(texto);
    const dados = comprimir ? deflateRawSync(bruto) : bruto;
    const loc = Buffer.alloc(30); loc.writeUInt32LE(0x04034b50, 0); loc.writeUInt16LE(comprimir ? 8 : 0, 8);
    loc.writeUInt32LE(dados.length, 18); loc.writeUInt32LE(bruto.length, 22); loc.writeUInt16LE(n.length, 26);
    const cen = Buffer.alloc(46); cen.writeUInt32LE(0x02014b50, 0); cen.writeUInt16LE(comprimir ? 8 : 0, 10);
    cen.writeUInt32LE(dados.length, 20); cen.writeUInt32LE(bruto.length, 24); cen.writeUInt16LE(n.length, 28); cen.writeUInt32LE(pos, 42);
    partes.push(loc, n, dados); central.push(cen, n); pos += 30 + n.length + dados.length;
  }
  const c = Buffer.concat(central), fim = Buffer.alloc(22);
  fim.writeUInt32LE(0x06054b50, 0); fim.writeUInt16LE(central.length / 2, 8); fim.writeUInt16LE(central.length / 2, 10);
  fim.writeUInt32LE(c.length, 12); fim.writeUInt32LE(pos, 16);
  const b = Buffer.concat([...partes, c, fim]);
  return b.buffer.slice(b.byteOffset, b.byteOffset + b.length);
}

// Uma mesa como o Bambu Studio grava em Metadata/slice_info.config.
const mesa = (seg, g, objetos, pulados = 0) => `<plate>
    <metadata key="index" value="1"/>
    <metadata key="prediction" value="${seg}"/>
    <metadata key="weight" value="${g}"/>
${Array.from({ length: objetos }, (_, i) => `    <object identify_id="${i}" name="Peça" skipped="${i < pulados}" />`).join('\n')}
    <filament id="1" type="PLA" color="#161616" used_m="1" used_g="${g}"/>
  </plate>`;
const info = (...mesas) => `<?xml version="1.0" encoding="UTF-8"?>\n<config>\n  <header/>\n  ${mesas.join('\n  ')}\n</config>`;
const fatiado = (...mesas) => zip({ '[Content_Types].xml': '<Types/>', 'Metadata/plate_1.json': '{}', 'Metadata/slice_info.config': info(...mesas) });

test('lê uma mesa de um arquivo fatiado', async () => {
  const m = await lerArquivoBambu(fatiado(mesa(23108, 75.77, 15)));
  assert.deepEqual(m, [{ segundos: 23108, gramas: 75.77, pecas: 15 }]);
});

test('lê arquivo sem compressão também', async () => {
  const b = zip({ 'Metadata/slice_info.config': info(mesa(600, 5, 2)) }, false);
  assert.deepEqual(await lerArquivoBambu(b), [{ segundos: 600, gramas: 5, pecas: 2 }]);
});

test('arquivo com várias mesas (Exportar todos os arquivos fatiados)', async () => {
  const m = await lerArquivoBambu(fatiado(mesa(23108, 75.77, 15), mesa(9072, 29.51, 5)));
  assert.equal(m.length, 2);
  assert.equal(m[1].pecas, 5);
});

test('soma as mesas da encomenda do Silverio: 4 mesas, 50 peças, 256,82 g, 21 h 47 min', () => {
  const t = somarMesas([
    { segundos: 23108, gramas: 75.77, pecas: 15 }, { segundos: 23107, gramas: 75.77, pecas: 15 },
    { segundos: 23110, gramas: 75.77, pecas: 15 }, { segundos: 9072, gramas: 29.51, pecas: 5 },
  ]);
  assert.deepEqual(t, { mesas: 4, pecas: 50, gramas: 256.82, horas: 21, minutos: 47 });
});

test('minutos arredondados: 59 min 40 s vira 1 h 0 min', () => {
  const t = somarMesas([{ segundos: 3580, gramas: 1, pecas: 1 }]);
  assert.equal(t.horas, 1); assert.equal(t.minutos, 0);
});

test('objetos pulados na mesa não contam como peça', () => {
  assert.equal(lerMesas(info(mesa(600, 5, 10, 3)))[0].pecas, 7);
});

test('projeto sem fatiar avisa "sem-fatiar"', async () => {
  const projeto = zip({ 'Metadata/slice_info.config': '<?xml version="1.0"?><config><header/></config>' });
  await assert.rejects(lerArquivoBambu(projeto), { message: 'sem-fatiar' });
  await assert.rejects(lerArquivoBambu(zip({ '3D/3dmodel.model': '<model/>' })), { message: 'sem-fatiar' });
});

test('arquivo que não é .3mf avisa "nao-e-zip"', async () => {
  const b = Buffer.from('isto não é um zip, é só um texto qualquer com tamanho suficiente');
  await assert.rejects(lerArquivoBambu(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), { message: 'nao-e-zip' });
});

test('nome da peça a partir do nome do arquivo', () => {
  assert.equal(nomeDoArquivo('Volleyball_Hair_Tie_Holder_v2_plate_1.gcode.3mf'), 'Volleyball Hair Tie Holder v2');
  assert.equal(nomeDoArquivo('Caixa Empilhavel_grande.gcode_plate_1.gcode.3mf'), 'Caixa Empilhavel grande');
  assert.equal(nomeDoArquivo('Suporte_XBOX.gcode.3mf'), 'Suporte XBOX');
  assert.equal(nomeDoArquivo('Chaveiro.3mf'), 'Chaveiro');
});
