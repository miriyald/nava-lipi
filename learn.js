const source = el('source');
const output = el('output');
let learning = true;
let composing = null;
let previous = null;

function render() {
  const text = source.value;
  output.classList.toggle('paired', learning);
  if (!learning) {
    output.textContent = text;
    return;
  }
  const body = document.createDocumentFragment();
  // Visual hints reuse the Telugu through the selected font. Only the base
  // word belongs to the selectable text, so copying never doubles a passage.
  for (const part of text.match(/[ఀ-౿][ఀ-౿\u200c\u200d]*|[^ఀ-౿]+/gu) || []) {
    if (!/^[ఀ-౿]/u.test(part)) {
      body.append(part);
      continue;
    }
    const word = document.createElement('span');
    word.className = 'word';
    word.dataset.read = part;
    word.textContent = part;
    if (el('practice').checked) {
      word.tabIndex = 0;
      word.setAttribute('role','button');
      word.setAttribute('aria-pressed','false');
    }
    body.append(word);
  }
  output.replaceChildren(body);
}
function view(learn) {
  learning = learn;
  el('learn').setAttribute('aria-pressed', learn);
  el('read').setAttribute('aria-pressed', !learn);
  el('practiceBox').hidden = !learn;
  el('guide').textContent = !learn ? 'Roman letters only. Copying keeps your Telugu text.' :
    el('practice').checked ? 'Read the Telugu first. Tap a word to show or hide its hint.' :
    'Match each Roman hint to the Telugu word below it. Hide hints to practise.';
  output.classList.toggle('practice', learn && el('practice').checked);
  render();
}
el('learn').onclick = () => view(true);
el('read').onclick = () => view(false);
el('practice').onchange = () => view(true);
output.onclick = event => {
  const word = event.target.closest('.word[role=button]');
  if (word) word.setAttribute('aria-pressed', word.getAttribute('aria-pressed') !== 'true');
};
output.onkeydown = event => {
  if (event.key==='Enter' || event.key===' ') {
    event.preventDefault();
    event.target.click();
  }
};
el('size').oninput = () => output.style.fontSize=el('size').value+'px';

function resetWord() {
  composing = null;
  el('raw').textContent = '';
}
function changed() {
  el('sample').value = '';
  el('message').textContent = '';
  el('undo').hidden = !previous;
  render();
}
function replace(value, start, end) {
  source.setRangeText(value, start, end, 'end');
  source.focus();
  source.scrollTop = source.selectionEnd===source.value.length ? source.scrollHeight : source.scrollTop;
  changed();
}
function remember() {
  previous = [source.value, source.selectionStart, source.selectionEnd];
}
el('undo').onclick = () => {
  resetWord();
  const [text,start,end] = previous;
  previous = null;
  source.value = text;
  source.focus();
  source.setSelectionRange(start,end);
  changed();
};
el('clear').onclick = () => {
  if (source.value) remember();
  resetWord();
  replace('',0,source.value.length);
};
el('sample').onchange = () => {
  remember();
  resetWord();
  source.value = samples[Number(el('sample').value)];
  el('message').textContent = '';
  el('undo').hidden = false;
  render();
};
el('paste').onclick = async () => {
  resetWord();
  try {
    const text = await navigator.clipboard.readText();
    if (!text) {
      el('message').textContent = 'The clipboard has no text.';
      return;
    }
    remember();
    replace(text,source.selectionStart,source.selectionEnd);
  } catch {
    source.focus();
    el('message').textContent = 'Use Ctrl+V, ⌘V or touch and hold in the box to paste.';
  }
};
el('convert').onclick = () => {
  resetWord();
  const selected = source.selectionStart!==source.selectionEnd;
  const start = selected ? source.selectionStart : 0;
  const end = selected ? source.selectionEnd : source.value.length;
  remember();
  replace(fromRTS(source.value.slice(start,end)),start,end);
};
function syncKeyboard() {
  const on = el('rts').checked;
  el('typing').textContent = on ? 'Type amma → అమ్మ or telugu → తెలుగు. Paste keeps the original text.' :
    'Use your keyboard or paste text. Turn on RTS to type Telugu with English letters.';
  source.lang = on ? 'en' : 'te';
}
syncKeyboard();
el('rts').onchange = () => {
  resetWord();
  syncKeyboard();
  source.focus();
};
source.onpointerdown = resetWord;
source.onblur = resetWord;
source.oncompositionstart = resetWord;
source.oninput = () => {
  resetWord();
  previous = null;
  changed();
};
source.onkeydown = event => {
  if (/^(Arrow|Home|End|Page|Escape)/.test(event.key) || event.ctrlKey || event.metaKey) resetWord();
};
source.onbeforeinput = event => {
  if (!el('rts').checked || event.isComposing || !event.cancelable) return;
  const start = source.selectionStart, end = source.selectionEnd;
  if (composing && (start!==end || end!==composing.end)) resetWord();
  let raw = composing?.raw || '';
  if (event.inputType==='deleteContentBackward' && raw) {
    raw = raw.slice(0,-1);
  } else if (event.inputType==='insertText' && event.data && /^[a-zA-Z@~'^_&#2]+$/.test(event.data)) {
    raw += event.data;
  } else {
    resetWord();
    return;
  }
  event.preventDefault();
  if (!composing) remember();
  const anchor = composing?.start ?? start;
  const text = fromRTS(raw);
  replace(text,anchor,end);
  composing = raw ? {raw,start:anchor,end:anchor+text.length} : null;
  el('raw').textContent = raw;
};
source.value = samples[0];
view(true);
