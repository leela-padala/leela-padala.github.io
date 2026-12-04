'use strict';
// The only stored setting is the visitor's appearance preference.
const themeChoice = document.querySelector('#theme-choice');
const deviceTheme = window.matchMedia('(prefers-color-scheme: dark)');
let chosenTheme = 'system';
try { const saved = localStorage.getItem('leela-portfolio-theme'); if (saved === 'light' || saved === 'dark') chosenTheme = saved; } catch (_) { /* Storage is optional. */ }
function applyTheme() {
  const dark = chosenTheme === 'dark' || (chosenTheme === 'system' && deviceTheme.matches);
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
  const color = document.querySelector('meta[name="theme-color"]');
  if (color) color.content = dark ? '#1c2521' : '#f7f8f5';
}
if (themeChoice) {
  themeChoice.value = chosenTheme;
  themeChoice.disabled = false;
  themeChoice.addEventListener('change', () => {
    chosenTheme = themeChoice.value;
    try { if (chosenTheme === 'system') localStorage.removeItem('leela-portfolio-theme'); else localStorage.setItem('leela-portfolio-theme', chosenTheme); } catch (_) { /* A blocked preference never prevents navigation. */ }
    applyTheme();
  });
}
deviceTheme.addEventListener('change', () => { if (chosenTheme === 'system') applyTheme(); });
applyTheme();
// These fixed illustrations do not run the private SOC Log Analyzer.
const examples = {
  failures: { rows:[['09:41:02','demo.alex','failed'],['09:41:18','demo.alex','failed'],['09:41:36','demo.alex','failed'],['09:42:04','demo.alex','failed']], note:'One account has four failed logins in about a minute. I would check the source and whether an old password or a scheduled task could explain them.' },
  spray: { rows:[['09:41:02','demo.alex','failed'],['09:41:18','demo.sam','failed'],['09:41:36','demo.jules','failed'],['09:42:04','demo.robin','failed']], note:'Several accounts have failed logins close together. I would check whether they came from the same source before treating this as possible password spraying.' },
  success: { rows:[['09:41:02','demo.alex','failed'],['09:41:18','demo.alex','failed'],['09:41:36','demo.alex','failed'],['09:42:04','demo.alex','success']], note:'A login succeeds after three failures. I would compare the source, device and MFA activity with the user’s usual behavior before deciding whether to escalate it.' }
};
const patternButtons = document.querySelectorAll('[data-pattern]');
if (patternButtons.length && document.querySelector('#log-rows') && document.querySelector('#pattern-note')) {
  document.querySelector('.pattern-buttons').hidden = false;
  const instructions = document.querySelector('.example-instructions');
  if (instructions) instructions.hidden = false;
}
patternButtons.forEach(button => button.addEventListener('click', () => {
  const example = examples[button.dataset.pattern];
  const tableBody = document.querySelector('#log-rows');
  const note = document.querySelector('#pattern-note');
  if (!example || !tableBody || !note) return;
  patternButtons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
  tableBody.replaceChildren(...example.rows.map(values => {
    const row = document.createElement('tr');
    values.forEach((value,index) => { const cell = document.createElement('td'); if (index === 2) { const result = document.createElement('span'); result.className = value === 'success' ? 'success' : 'failure'; result.textContent = value; cell.append(result); } else cell.textContent = value; row.append(cell); });
    return row;
  }));
  note.textContent = example.note;
}));
// Preserve links into sections that were previously expanded by default.
function revealLinkedNote() {
  if (!location.hash) return;
  let target;
  try { target = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (_) { return; }
  if (!target) return;
  for (let parent = target.parentElement; parent; parent = parent.parentElement) if (parent instanceof HTMLDetailsElement) parent.open = true;
}
window.addEventListener('hashchange',revealLinkedNote);
revealLinkedNote();
// Load anonymous visit statistics after the page has finished loading.
// The site token is a public identifier, not an account access credential.
if (location.hostname === 'leela-padala.github.io') {
  const loadVisitCounter = () => {
    const beacon = document.createElement('script');
    beacon.src = 'https://static.cloudflareinsights.com/beacon.min.js';
    beacon.type = 'module';
    beacon.async = true;
    beacon.dataset.cfBeacon = JSON.stringify({token:'9683fdd92c38409f9f4b51ec1737687c'});
    document.head.append(beacon);
  };
  const scheduleVisitCounter = () => {
    if ('requestIdleCallback' in window) window.requestIdleCallback(loadVisitCounter,{timeout:2000});
    else window.setTimeout(loadVisitCounter,0);
  };
  if (document.readyState === 'complete') scheduleVisitCounter();
  else window.addEventListener('load',scheduleVisitCounter,{once:true});
}
