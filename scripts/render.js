// Renders <folder>/trips.json to video.mp4 and preview.jpg. Usage: node render.js <folder> [--serve] [--browser <path>]
const http = require('http'), fs = require('fs'), os = require('os'), path = require('path'), { spawn } = require('child_process');
const args = process.argv.slice(2), dir = path.resolve(args[0] || '.'), serve = args.includes('--serve');
const given = args.includes('--browser') ? args[args.indexOf('--browser') + 1] : null;
if (!fs.existsSync(path.join(dir, 'trips.json'))) { console.error('No trips.json in ' + dir); process.exit(1); }
const files = { '/': [path.join(__dirname, '..', 'assets', 'video.html'), 'text/html; charset=utf-8'], '/trips.json': [path.join(dir, 'trips.json'), 'application/json'], '/video.mp4': [path.join(dir, 'video.mp4'), 'video/mp4'] };
let child, profile, origin, timer;
function finish(code) {
  clearTimeout(timer);
  const end = () => { try { if (profile) fs.rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 }); } catch {} process.exit(code); };
  if (child && child.exitCode === null) { child.once('exit', end); child.kill(); setTimeout(end, 4000); } else end();
}
const server = http.createServer((q, r) => {
  if (q.method === 'POST') {
    // Only our own page may write files.
    if (q.headers.origin !== origin) { r.statusCode = 403; return r.end(); }
    const parts = []; q.on('data', d => parts.push(d));
    q.on('end', () => { const b = Buffer.concat(parts); r.end('ok');
      if (q.url === '/save') { fs.writeFileSync(path.join(dir, 'video.mp4'), b); console.log('Saved ' + path.join(dir, 'video.mp4')); }
      else if (q.url === '/preview') { fs.writeFileSync(path.join(dir, 'preview.jpg'), b); console.log('Saved ' + path.join(dir, 'preview.jpg')); }
      else if (q.url === '/log') console.log(b.toString());
      else if (q.url === '/done' && !serve) { const m = b.toString(); console.log(m); finish(m.startsWith('Failed') ? 1 : 0); } });
    return;
  }
  const f = files[q.url.split('?')[0]];
  if (!f || !fs.existsSync(f[0])) { r.statusCode = 404; return r.end(); }
  r.setHeader('Content-Type', f[1]); r.end(fs.readFileSync(f[0]));
});
server.listen(0, '127.0.0.1', () => {
  origin = 'http://127.0.0.1:' + server.address().port;
  if (serve) return console.log('Open ' + origin + ' and press Make MP4. Ctrl+C stops the server.');
  const env = process.env, tries = [given, ...[env.ProgramFiles, env['ProgramFiles(x86)'], env.LOCALAPPDATA].filter(Boolean).flatMap(p => [path.join(p, 'Google/Chrome/Application/chrome.exe'), path.join(p, 'BraveSoftware/Brave-Browser/Application/brave.exe')]),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser', '/usr/bin/google-chrome', '/usr/bin/brave-browser', '/usr/bin/chromium'];
  const exe = tries.find(p => p && fs.existsSync(p));
  if (!exe) { console.error('No Chrome or Brave found; pass --browser <path> or use --serve'); process.exit(1); }
  profile = fs.mkdtempSync(path.join(os.tmpdir(), 'travel-video-'));
  child = spawn(exe, ['--headless=new', '--no-first-run', '--user-data-dir=' + profile, '--window-size=1200,1000', origin + '/?auto=1'], { stdio: 'ignore' });
  child.on('error', e => { console.error('Browser failed to start: ' + e.message); finish(1); });
  timer = setTimeout(() => { console.error('Failed: no result after 9 minutes; try --serve'); finish(1); }, 9 * 60e3);
});
