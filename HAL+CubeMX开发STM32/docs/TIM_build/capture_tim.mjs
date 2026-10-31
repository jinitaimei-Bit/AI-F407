import fs from 'node:fs';
import path from 'node:path';

const PORT = Number(process.env.CDP_PORT || 9230);
const OUT = process.argv[2];
const HTML = process.argv[3];
fs.mkdirSync(OUT, { recursive: true });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

const list = await fetch(`http://127.0.0.1:${PORT}/json`).then(r => r.json());
const page = list.find(t => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((res, rej) => {
  ws.addEventListener('open', res, { once: true });
  ws.addEventListener('error', rej, { once: true });
});
let seq = 0;
const pending = new Map();
ws.addEventListener('message', ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) {
    const p = pending.get(m.id); pending.delete(m.id);
    m.error ? p.reject(new Error(JSON.stringify(m.error))) : p.resolve(m.result);
  }
});
const send = (method, params = {}) => {
  const id = ++seq;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((resolve, reject) => pending.set(id, { resolve, reject }));
};
const evalJs = async expression => {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails));
  return r.result?.value;
};
await send('Page.enable');
await send('Runtime.enable');
await send('Page.addScriptToEvaluateOnNewDocument', {
  source: 'window.__errs=[];window.addEventListener("error",e=>window.__errs.push(String(e.message)));window.addEventListener("unhandledrejection",e=>window.__errs.push(String(e.reason)));'
});
await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 1200, deviceScaleFactor: 1, mobile: false });
const loaded = new Promise(resolve => {
  const h = ev => { const m = JSON.parse(ev.data); if (m.method === 'Page.loadEventFired') { ws.removeEventListener('message', h); resolve(); } };
  ws.addEventListener('message', h);
});
await send('Page.navigate', { url: HTML });
await loaded;
await sleep(900);
await evalJs('document.fonts.ready.then(()=>true)');

async function shot(name, sel, extra = 0) {
  await evalJs(`(() => {
    document.documentElement.style.scrollBehavior = 'auto';
    const el = document.querySelector(${JSON.stringify(sel)});
    if (!el) return;
    const y = el.getBoundingClientRect().top + window.scrollY + ${extra};
    window.scrollTo({ top: Math.max(0, y), behavior: 'instant' });
  })()`);
  await sleep(350);
  const r = await send('Page.captureScreenshot', { format: 'png', fromSurface: true });
  fs.writeFileSync(path.join(OUT, name + '.png'), Buffer.from(r.data, 'base64'));
}

await shot('00-hero', '#overview', 0);
await shot('01-map', '#map', 0);
await shot('02-basics', '#basics', 0);
await shot('03-calculator', '#calculator', 0);
await shot('04-interrupt', '#interrupt', 0);
await shot('05-pwm', '#pwm', 0);
await shot('06-capture', '#capture', 0);
await shot('07-encoder', '#encoder', 0);
await shot('08-migration', '#migration', 0);
await shot('09-pid', '#pid', 0);
await shot('10-debug', '#debug', 0);

// Calculator sanity
await evalJs("document.querySelector('.preset[data-clock=\"84\"]').click()");
await sleep(200);
console.log('calc 84 / 8399 / 99:', await evalJs("document.querySelector('#update-frequency').textContent"), await evalJs("document.querySelector('#update-period').textContent"));

// Tab sanity
await evalJs("document.querySelector('#it-f407-tab').click()");
await sleep(150);
console.log('active tab:', await evalJs("document.querySelector('#it-f407-tab').getAttribute('aria-selected')"), 'panel hidden:', await evalJs("document.querySelector('#it-f407').hidden"));

// Copy button exists and code cards count
console.log('code cards:', await evalJs("document.querySelectorAll('.code-card').length"));
console.log('copy buttons:', await evalJs("document.querySelectorAll('.copy-button').length"));
console.log('errors:', await evalJs("window.__errs"));
ws.close();
