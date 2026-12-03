// Código do modelo no MakerWorld (makerworld.com). Os meninos colam o link do modelo
// (ou só o número) e o app guarda o número do modelo e, se tiver, o do perfil de impressão.
// Ex.: https://makerworld.com/pt/models/3165354-our-lady-of-the-rosary#profileId-3577775
//      → { mk: '3165354', mkPerfil: '3577775' }

const NUM = /^[0-9]{1,12}$/;

// Devolve {} para campo vazio, { mk, mkPerfil? } quando entende, ou null quando não entende.
export function lerMK(texto) {
  const t = String(texto ?? '').trim();
  if (!t) return {};
  const modelo = t.match(/models\/([0-9]{1,12})(?![0-9])/i);
  const perfil = t.match(/profileId[-=]([0-9]{1,12})(?![0-9])/i);
  let mk = modelo?.[1];
  if (!mk) {
    const s = t.replace(/^mk\s*/i, '').trim();          // aceita "3165354" e "MK 3165354"
    if (NUM.test(s)) mk = s;
  }
  if (!mk) return null;
  return perfil ? { mk, mkPerfil: perfil[1] } : { mk };
}

// Link do modelo no MakerWorld (abre direto no perfil de impressão, se guardado).
export function linkMK(p) {
  if (!p || !NUM.test(String(p.mk ?? ''))) return '';
  const perfil = NUM.test(String(p.mkPerfil ?? '')) ? `#profileId-${p.mkPerfil}` : '';
  return `https://makerworld.com/pt/models/${p.mk}${perfil}`;
}

// Texto que volta para o campo ao editar (o link completo, para os meninos reconhecerem).
export const textoMK = p => linkMK(p);
