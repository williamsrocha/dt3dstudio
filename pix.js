// Pix "Copia e Cola" (BR Code estático, padrão EMV usado pelo Banco Central).
// O cliente cola esse código no app do banco (Pix → Pix Copia e Cola) e o valor já vem preenchido.
// Módulo puro, sem tela: testado em tests/pix.test.mjs.

// Cada campo do código: ID (2 dígitos) + tamanho (2 dígitos) + valor.
const campo = (id, valor) => id + String(valor.length).padStart(2, '0') + valor;

// Nome e cidade vão sem acento, em maiúsculas e só com letras, números e espaço (exigência do padrão).
export function limparTexto(txt, max) {
  return String(txt || '').normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^A-Za-z0-9 ]/g, '').replace(/\s+/g, ' ').trim().toUpperCase().slice(0, max).trim();
}

// CRC16-CCITT (polinômio 0x1021, valor inicial 0xFFFF): o dígito verificador do final do código.
export function crc16(txt) {
  let crc = 0xFFFF;
  for (const ch of txt) {
    crc ^= ch.charCodeAt(0) << 8;
    for (let i = 0; i < 8; i++) crc = (crc & 0x8000) ? ((crc << 1) ^ 0x1021) & 0xFFFF : (crc << 1) & 0xFFFF;
  }
  return crc.toString(16).toUpperCase().padStart(4, '0');
}

// Monta o código. valor em reais (ex.: 13 → "13.00"); txid identifica o pedido (só letras e números, até 25).
export function pixCopiaECola({ chave, nome, cidade, valor, txid }) {
  const conta = campo('00', 'br.gov.bcb.pix') + campo('01', String(chave || '').trim());
  const id = String(txid || '').replace(/[^A-Za-z0-9]/g, '').slice(0, 25) || '***';
  const corpo = campo('00', '01')
    + campo('26', conta)
    + campo('52', '0000')
    + campo('53', '986')                                        // real brasileiro
    + (valor > 0 ? campo('54', valor.toFixed(2)) : '')
    + campo('58', 'BR')
    + campo('59', limparTexto(nome, 25))
    + campo('60', limparTexto(cidade, 15))
    + campo('62', campo('05', id))
    + '6304';
  return corpo + crc16(corpo);
}

// O que falta para gerar o código (lista vazia = pode gerar).
export function faltaParaPix({ chave, nome, cidade }) {
  const falta = [];
  if (!String(chave || '').trim()) falta.push('a chave Pix');
  if (!limparTexto(nome, 25)) falta.push('o nome do recebedor');
  if (!limparTexto(cidade, 15)) falta.push('a cidade');
  return falta;
}
