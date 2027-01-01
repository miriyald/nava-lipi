// Writer-only preprocessing. The shared Chandam keyboard stays case-sensitive.
const escapeKey = '`';
function protectWords(text) {
  return text.replace(/\S+/gu, word => word.startsWith(escapeKey) ? word : escapeKey + word);
}

function prepareWriter(text, easy = false) {
  let rts = '', unicode = '';
  for (let word of text.match(/\s+|\S+/gu) || []) {
    // Preserve the whole token, including query strings and terminal punctuation.
    const address = /^[([{"'“‘]*(?:https?:\/\/|www\.)/i.test(word) ||
      /^[^@\s]+@[^@\s]+\.[a-z]{2,}\b/i.test(word);
    if (!word.includes(escapeKey) && (address || /^[#&^_]/.test(word))) {
      word = escapeKey + word;
    }
    const pos = word.indexOf(escapeKey);
    let input = pos < 0 ? word : word.slice(0,pos);
    const literal = pos < 0 ? '' : word.slice(pos);
    if (easy) {
      // Only whole, lower-case Roman words. Preserve explicit RTS case.
      input = input.replace(/[a-zA-Z~]+/g, key => {
        if (!/^[a-z]+$/.test(key)) return key;
        return key.replace(/^shree$/, 'SrI').replace(/^shri$/, 'Sri')
                  .replace(/([aeiou])m$/, '$1M');
      });
    }
    rts += input + literal;
    unicode += fromRTS(input) + literal.replaceAll(escapeKey,'');
  }
  return {rts, unicode};
}
