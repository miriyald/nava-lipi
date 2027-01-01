// Telugu input compatible with Chandam's beta RTS table.
// Each entry stores the stand-alone form and the form following a consonant.
const rtsKeys = new Map();
function addKeys(keys, standalone, attached, pending = false) {
  for (const key of keys.split(' ')) rtsKeys.set(key, {standalone, attached, pending});
}
for (const [keys, vowel, sign] of [
  ['a','అ',''],["A aa a'",'ఆ','ా'],['i','ఇ','ి'],["I ii ee i'",'ఈ','ీ'],
  ['u','ఉ','ు'],["U uu oo u'",'ఊ','ూ'],['R','ఋ','ృ'],['Ru','ౠ','ౄ'],
  ['~l','ఌ','ౢ'],['~L','ౡ','ౣ'],['e','ఎ','ె'],["E ea e'",'ఏ','ే'],
  ['ai','ఐ','ై'],['o','ఒ','ొ'],["O oa o'",'ఓ','ో'],['au ou','ఔ','ౌ']
]) addKeys(keys, vowel, sign);

const consonants = {
  k:'క','kh K':'ఖ',g:'గ','gh G':'ఘ','~m':'ఙ','ch c':'చ','Ch C':'ఛ',j:'జ','jh J':'ఝ','~n':'ఞ',
  T:'ట',Th:'ఠ',D:'డ',Dh:'ఢ',N:'ణ',t:'త',th:'థ',d:'ద',dh:'ధ',n:'న',
  p:'ప','ph f P':'ఫ',b:'బ','bh B':'భ',m:'మ',y:'య',r:'ర','~r':'ఱ',
  l:'ల',L:'ళ','v w':'వ',S:'శ',sh:'ష',s:'స',h:'హ',x:'క్ష'
};
for (const [keys, letter] of Object.entries(consonants)) {
  addKeys(keys, letter, '్'+letter, true);
  for (const key of keys.split(' ')) {
    const prefixes = 'కఖగఘచఛజఝటఠడఢతథదధపఫబభశషస'.includes(letter) ? 'nm' : letter==='వ' ? 'm' : '';
    for (const prefix of prefixes) addKeys(prefix+key, 'ం'+letter, 'ం'+letter, true);
  }
}
for (const [keys, mark] of Object.entries({'@M @m':'ఁ',M:'ం','@h':'ః','@2':'ఽ','_ #':''})) {
  addKeys(keys, mark, mark);
}
addKeys('^ &', '', '్');

function fromRTS(raw) {
  let result = '', pending = false;
  for (let i = 0; i < raw.length;) {
    let size = Math.min(3,raw.length-i);
    while (size && !rtsKeys.has(raw.slice(i,i+size))) size--;
    if (!size) {
      result += (pending ? '్' : '') + raw[i++];
      pending = false;
      continue;
    }
    const token = rtsKeys.get(raw.slice(i,i+size));
    result += pending ? token.attached : token.standalone;
    pending = token.pending;
    i += size;
  }
  return result + (pending ? '్' : '');
}
