// Varre a Biblioteca de Anúncios da Meta por termo (ou página) em Chrome headless próprio, sem login, em série.
// Lê o DOM de cada card (não depende da leitura truncada do navegador do Overclock).
//
// Uso: node varrer_meta.mjs SAIDA.json --pais US --max 60 [--start-max AAAA-MM-DD] "termo 1" "termo 2" ...
//      node varrer_meta.mjs SAIDA.json --pais US --max 300 --pagina PAGE_ID [--pagina PAGE_ID2]
// - Acrescenta em SAIDA.json ({protocolo, anuncios, nao_consegui}), deduplicando por ID; grava após cada busca.
// - Node 22+ (no Overclock: /Applications/Overclock.app/Contents/Resources/sidecar/bin/node). Conta como 1 navegador.
// - Somente leitura. Pausa de 6 s entre buscas. Para no primeiro 403/bloqueio.
// - `midia` = nome do arquivo da capa do vídeo (ou da imagem principal): identifica o criativo. Mesma legenda com
//   `midia` diferente = vídeos diferentes; não junte esses anúncios como se fossem o mesmo anúncio.
import fs from 'fs'; import os from 'os'; import path from 'path'; import { spawn } from 'child_process';

const a = process.argv.slice(2); const out = a.shift();
let pais = 'US', max = 60, startMax = null; const termos = [], paginas = [];
for (let i = 0; i < a.length; i++) {
  if (a[i] === '--pais') pais = a[++i]; else if (a[i] === '--max') max = +a[++i];
  else if (a[i] === '--start-max') startMax = a[++i]; else if (a[i] === '--pagina') paginas.push(a[++i]); else termos.push(a[i]);
}
const MESES = { jan: 1, fev: 2, mar: 3, abr: 4, mai: 5, jun: 6, jul: 7, ago: 8, set: 9, out: 10, nov: 11, dez: 12 };
const dataISO = s => { const m = s && s.match(/(\d{1,2}) de (\w{3})\.? de (\d{4})/); return m ? `${m[3]}-${String(MESES[m[2]]).padStart(2, '0')}-${m[1].padStart(2, '0')}` : 'n/v'; };

const db = fs.existsSync(out) ? JSON.parse(fs.readFileSync(out, 'utf8')) : { protocolo: [], anuncios: [], nao_consegui: [] };
const vistos = new Map(db.anuncios.map(x => [x.id, x]));
const PORTA = 9335; const sleep = ms => new Promise(r => setTimeout(r, ms));
const vivo = async () => { try { await fetch(`http://127.0.0.1:${PORTA}/json/version`); return true; } catch { return false; } };
const chrome = spawn(process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${PORTA}`,
  `--user-data-dir=${fs.mkdtempSync(path.join(os.tmpdir(), 'varrer-chrome-'))}`, '--no-first-run', '--lang=pt-BR', 'about:blank'], { stdio: 'ignore' });
for (let i = 0; i < 30 && !(await vivo()); i++) await sleep(500);
const alvo = await (await fetch(`http://127.0.0.1:${PORTA}/json/new?about:blank`, { method: 'PUT' })).json();
const ws = new WebSocket(alvo.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let n = 0; const pend = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } };
const cmd = (method, params = {}) => new Promise(r => { const id = ++n; pend[id] = r; ws.send(JSON.stringify({ id, method, params })); });
const av = async e => (await cmd('Runtime.evaluate', { expression: e, returnByValue: true })).result?.result?.value;
await cmd('Emulation.setDeviceMetricsOverride', { width: 1280, height: 1600, deviceScaleFactor: 1, mobile: false });

const EXTRAI = `(()=>{const r=[];const nos=[...document.querySelectorAll('div,span')].filter(e=>e.childElementCount===0&&/Identificação da biblioteca: \\d+/.test(e.textContent));
for(const no of nos){const id=no.textContent.match(/(\\d{6,})/)[1];let c=no;while(c.parentElement&&(c.parentElement.innerText.match(/Identificação da biblioteca/g)||[]).length===1)c=c.parentElement;
const t=c.innerText;const pag=[...c.querySelectorAll('a[href*="facebook.com/"]')].find(x=>!/l\\.facebook|ads\\/library/.test(x.href));
const dest=[...c.querySelectorAll('a[href*="l.facebook.com/l.php"]')].map(x=>{try{return decodeURIComponent(new URL(x.href).searchParams.get('u')||'')}catch{return''}}).find(Boolean)||'';
const pid=(t.match(/view_all_page_id=(\\d+)/)||[])[1]||'';
const vd=c.querySelector('video');const im=[...c.querySelectorAll('img')].sort((a,b)=>b.naturalWidth*b.naturalHeight-a.naturalWidth*a.naturalHeight)[0];
const mu=(vd&&(vd.poster||vd.currentSrc||vd.src))||(im&&im.naturalWidth>150?im.src:'');let midia='';try{midia=mu?new URL(mu).pathname.split('/').pop():''}catch{}
r.push({id,t,pagina_link:pag?pag.href:'',destino:dest,video:!!vd,midia,imgs:c.querySelectorAll('img').length,carrossel:/Próximos itens|Itens anteriores/.test(t)})}return JSON.stringify(r)})()`;

async function buscar(url, rotulo, limite) {
  await cmd('Page.navigate', { url }); await sleep(12000);
  let ultimo = 0, parado = 0, lista = [];
  for (let i = 0; i < 40 && parado < 3; i++) {
    lista = JSON.parse(await av(EXTRAI) || '[]');
    if (lista.length >= limite) break;
    parado = lista.length === ultimo ? parado + 1 : 0; ultimo = lista.length;
    await av('window.scrollTo(0, document.body.scrollHeight)'); await sleep(3500);
  }
  const txt = (await av('document.body.innerText')) || '';
  const total = (txt.match(/~?([\d.,]+\s*(mil)?)\s+resultados?/) || [])[1] || 'n/v';
  const bloq = /HTTP ERROR 403|temporariamente bloqueado|Temporarily Blocked/i.test(txt);
  let novos = 0;
  for (const c of lista.slice(0, limite)) {
    const linhas = c.t.split('\n').map(s => s.trim()).filter(s => s && s !== '​');
    const ip = linhas.indexOf('Patrocinado');
    const pagina = ip > 0 ? linhas[ip - 1] : 'n/v';
    const corpo = ip >= 0 ? linhas.slice(ip + 1).filter(s => !/^\d+:\d+ \/ \d+:\d+$/.test(s)).join('\n') : '';
    const vari = (c.t.match(/(\d+) anúncios usam esse criativo/) || [])[1];
    const reg = { id: c.id, pagina, pagina_link: c.pagina_link, inicio: dataISO((c.t.match(/Veiculação iniciada em ([^\n]+)/) || [])[1]),
      status: /\nAtivo\n|^Ativo/.test(c.t) ? 'ativo' : 'n/v', texto: corpo.slice(0, 3000),
      formato: c.video ? 'vídeo' : (c.carrossel ? 'carrossel' : (c.imgs > 1 ? 'imagem' : 'n/v')),
      variacoes: vari ? `${vari} anúncios usam esse criativo` : (/várias versões/.test(c.t) ? 'várias versões' : 'n/v'),
      midia: c.midia || 'n/v', destino: c.destino, termo: rotulo, link: `https://www.facebook.com/ads/library/?id=${c.id}` };
    if (vistos.has(c.id)) { const v = vistos.get(c.id); if (!v.termos) v.termos = [v.termo]; if (!v.termos.includes(rotulo)) v.termos.push(rotulo); }
    else { vistos.set(c.id, reg); db.anuncios.push(reg); novos++; }
  }
  db.protocolo.push({ termo: rotulo, pais, url, data_hora: new Date().toISOString(), criterio_parada: lista.length >= limite ? `${limite} anúncios` : '3 rolagens sem novos',
    total_exibido: total, coletados: Math.min(lista.length, limite), novos, bloqueios: bloq ? '403/bloqueio' : '' });
  fs.writeFileSync(out, JSON.stringify(db, null, 1));
  console.log(JSON.stringify({ termo: rotulo, total_exibido: total, coletados: Math.min(lista.length, limite), novos }));
  return bloq;
}

const base = `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=${pais}&media_type=all`;
for (const t of termos) {
  const url = `${base}&q=${encodeURIComponent(t)}&search_type=keyword_unordered&sort_data[mode]=total_impressions&sort_data[direction]=desc${startMax ? `&start_date[max]=${startMax}` : ''}`;
  if (await buscar(url, startMax ? `${t} [início ≤ ${startMax}]` : t, max)) { db.nao_consegui.push(`bloqueio em "${t}"`); break; }
  await sleep(6000);
}
for (const p of paginas) {
  const url = `${base}&view_all_page_id=${p}&search_type=page`;
  if (await buscar(url, `página ${p}`, max)) { db.nao_consegui.push(`bloqueio na página ${p}`); break; }
  await sleep(6000);
}
fs.writeFileSync(out, JSON.stringify(db, null, 1)); ws.close(); chrome.kill();
