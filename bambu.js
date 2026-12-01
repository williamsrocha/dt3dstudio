// Lê arquivos fatiados do Bambu Studio (.gcode.3mf) direto no navegador.
// O arquivo não sai do aparelho: é aberto aqui mesmo, sem servidor.
// Módulo puro (sem tela), testado em tests/bambu.test.mjs.
//
// Um .3mf é um ZIP. O fatiador grava em Metadata/slice_info.config, para cada mesa:
//   <metadata key="prediction" value="segundos"/>  tempo de impressão
//   <metadata key="weight" value="gramas"/>        filamento (já com a purga do AMS)
//   <object .../>                                  um por objeto na mesa

const ARQUIVO_INFO = 'Metadata/slice_info.config';

// Acha um arquivo dentro do ZIP e devolve o texto dele (ou null se não existir).
async function lerDoZip(buffer, nomeProcurado) {
  const dv = new DataView(buffer);
  // Fim do diretório central: assinatura 0x06054b50, procurada de trás para frente.
  let fim = -1;
  for (let i = buffer.byteLength - 22; i >= Math.max(0, buffer.byteLength - 65557); i--) {
    if (dv.getUint32(i, true) === 0x06054b50) { fim = i; break; }
  }
  if (fim < 0) throw new Error('nao-e-zip');
  const total = dv.getUint16(fim + 10, true);
  let p = dv.getUint32(fim + 16, true);
  const dec = new TextDecoder();
  for (let k = 0; k < total; k++) {
    if (dv.getUint32(p, true) !== 0x02014b50) throw new Error('nao-e-zip');
    const metodo = dv.getUint16(p + 10, true);
    const tamanho = dv.getUint32(p + 20, true);
    const nLen = dv.getUint16(p + 28, true), eLen = dv.getUint16(p + 30, true), cLen = dv.getUint16(p + 32, true);
    const local = dv.getUint32(p + 42, true);
    const nome = dec.decode(new Uint8Array(buffer, p + 46, nLen));
    p += 46 + nLen + eLen + cLen;
    if (nome !== nomeProcurado) continue;
    const ini = local + 30 + dv.getUint16(local + 26, true) + dv.getUint16(local + 28, true);
    const dados = new Uint8Array(buffer, ini, tamanho);
    if (metodo === 0) return dec.decode(dados);
    if (metodo !== 8) throw new Error('formato');
    const stream = new Blob([dados]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
    return await new Response(stream).text();
  }
  return null;
}

// Lê as mesas de um slice_info.config: [{ segundos, gramas, pecas }]
export function lerMesas(xml) {
  const mesas = [];
  for (const m of xml.matchAll(/<plate>([\s\S]*?)<\/plate>/g)) {
    const bloco = m[1];
    const valor = k => { const r = bloco.match(new RegExp(`key="${k}"\\s+value="([^"]*)"`)); return r ? parseFloat(r[1]) : NaN; };
    const segundos = valor('prediction'), gramas = valor('weight');
    if (!(segundos > 0) || !(gramas >= 0)) continue;
    const pecas = (bloco.match(/<object\b[^>]*>/g) || []).filter(o => !/skipped="true"/.test(o)).length;
    mesas.push({ segundos, gramas, pecas: Math.max(1, pecas) });
  }
  return mesas;
}

// Lê um arquivo do Bambu Studio. Devolve as mesas, ou lança um erro com motivo:
//   'nao-e-zip'    não é um arquivo .3mf
//   'sem-fatiar'   é um projeto que não foi fatiado (falta exportar o arquivo fatiado)
export async function lerArquivoBambu(buffer) {
  const xml = await lerDoZip(buffer, ARQUIVO_INFO);
  const mesas = xml ? lerMesas(xml) : [];
  if (!mesas.length) throw new Error('sem-fatiar');
  return mesas;
}

// Soma as mesas: o que a calculadora pede (impressão inteira).
export function somarMesas(mesas) {
  const segundos = mesas.reduce((s, m) => s + m.segundos, 0);
  const minutosTotais = Math.round(segundos / 60);
  return {
    mesas: mesas.length,
    pecas: mesas.reduce((s, m) => s + m.pecas, 0),
    gramas: Math.round(mesas.reduce((s, m) => s + m.gramas, 0) * 100) / 100,
    horas: Math.floor(minutosTotais / 60),
    minutos: minutosTotais % 60,
  };
}

// Nome da peça a partir do nome do arquivo: "Volleyball_Hair_Tie_Holder_v2_plate_1.gcode.3mf" → "Volleyball Hair Tie Holder v2"
export function nomeDoArquivo(nome) {
  return String(nome)
    .replace(/\.gcode\.3mf$|\.3mf$/i, '')
    .replace(/[_ -]*plate[_ -]*\d+$/i, '')
    .replace(/\.gcode$/i, '')
    .replace(/_+/g, ' ').replace(/\s+/g, ' ').trim()
    .slice(0, 100);
}
