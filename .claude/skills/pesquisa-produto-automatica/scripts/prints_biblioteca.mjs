// Print do card de cada anúncio na Biblioteca de Anúncios da Meta (sem login, um por vez).
//
// Uso: node prints_biblioteca.mjs PASTA_SAIDA ID1 ID2 ...
//      node prints_biblioteca.mjs PASTA_SAIDA --ids arquivo.txt   (um ID por linha)
//
// - Precisa de Node 22+ (WebSocket nativo). No Overclock: /Applications/Overclock.app/Contents/Resources/sidecar/bin/node
// - Abre um Chrome headless próprio (perfil temporário, porta 9333) se nenhum estiver ouvindo na porta,
//   e o fecha no fim. CHROME=/caminho/do/chrome para outro binário. Conta como 1 navegador no limite de 2.
// - Para cada ID: abre ?id=ID, espera o card carregar (~18 s), recorta o [role=dialog] que contém o ID
//   e grava PASTA_SAIDA/ID.png + uma linha em PASTA_SAIDA/info.jsonl (status ativo/inativo, texto do card).
// - Alguns IDs de anúncios com "várias versões" abrem o card de outro ID: a linha sai com "SEM_CARD"; registre.
// - O <video> do card é SD (360p). Para o vídeo em HD use transcrever.py --so-baixar.
// - Somente leitura: não clica em nada. Pausa de 5 s entre anúncios. Pare no primeiro 403/bloqueio.
import fs from 'fs';
import os from 'os';
import path from 'path';
import { spawn } from 'child_process';

const args = process.argv.slice(2);
const out = args.shift();
if (!out) { console.error('uso: node prints_biblioteca.mjs PASTA_SAIDA ID... | --ids arquivo.txt'); process.exit(1); }
let ids = args;
if (args[0] === '--ids') ids = fs.readFileSync(args[1], 'utf8').split(/\s+/).filter(x => /^\d+$/.test(x));
fs.mkdirSync(out, { recursive: true });

const PORTA = 9333;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const vivo = async () => { try { await fetch(`http://127.0.0.1:${PORTA}/json/version`); return true; } catch { return false; } };

let chrome = null;
if (!(await vivo())) {
  const bin = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
  const perfil = fs.mkdtempSync(path.join(os.tmpdir(), 'prints-chrome-'));
  chrome = spawn(bin, ['--headless=new', `--remote-debugging-port=${PORTA}`, `--user-data-dir=${perfil}`,
    '--no-first-run', '--lang=pt-BR', 'about:blank'], { stdio: 'ignore' });
  for (let i = 0; i < 30 && !(await vivo()); i++) await sleep(500);
  if (!(await vivo())) { console.error('Chrome não respondeu na porta ' + PORTA); process.exit(1); }
}

const alvo = await (await fetch(`http://127.0.0.1:${PORTA}/json/new?about:blank`, { method: 'PUT' })).json();
const ws = new WebSocket(alvo.webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let n = 0; const pend = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } };
const cmd = (method, params = {}) => new Promise(r => { const id = ++n; pend[id] = r; ws.send(JSON.stringify({ id, method, params })); });
const avaliar = async expr => (await cmd('Runtime.evaluate', { expression: expr, returnByValue: true })).result?.result?.value;

await cmd('Emulation.setDeviceMetricsOverride', { width: 1280, height: 1500, deviceScaleFactor: 1, mobile: false });
for (const id of ids) {
  await cmd('Page.navigate', { url: 'about:blank' }); await sleep(1500);
  await cmd('Page.navigate', { url: `https://www.facebook.com/ads/library/?id=${id}&country=ALL&active_status=all` });
  await sleep(18000);
  const txt = (await avaliar('document.body.innerText')) || '';
  const info = JSON.parse(await avaliar(`(()=>{const d=[...document.querySelectorAll('[role=dialog]')].find(x=>x.innerText.includes('${id}')&&x.getBoundingClientRect().width>300);const b=d&&d.getBoundingClientRect();return JSON.stringify({b:b&&{x:b.x,y:b.y,w:b.width,h:b.height}})})()`));
  const p = { format: 'png' };
  if (info.b && info.b.h > 100) p.clip = { x: Math.max(0, info.b.x - 10), y: Math.max(0, info.b.y - 10), width: info.b.w + 20, height: Math.min(info.b.h + 20, 1500), scale: 1 };
  const s = await cmd('Page.captureScreenshot', p);
  const cardTxt = txt.slice(Math.max(0, txt.indexOf('Link para o anúncio')), txt.indexOf(id) + id.length);
  const status = /\nInativo\n/.test(cardTxt) ? 'inativo' : (/\nAtivo\n/.test(cardTxt) ? 'ativo' : 'n/v');
  const card = Boolean(info.b) && txt.includes(id);
  fs.writeFileSync(path.join(out, `${id}.png`), Buffer.from(s.result.data, 'base64'));
  fs.appendFileSync(path.join(out, 'info.jsonl'), JSON.stringify({ id, card, status, data: new Date().toISOString().slice(0, 10), texto: txt.slice(Math.max(0, txt.indexOf('Link para o anúncio'))).slice(0, 4000) }) + '\n');
  console.log(id, card ? 'card' : 'SEM_CARD', status);
  if (/HTTP ERROR 403|Você está temporariamente bloqueado|You're Temporarily Blocked/i.test(txt)) { console.error('bloqueio: parei'); break; }
  await sleep(5000);
}
ws.close();
if (chrome) chrome.kill();
