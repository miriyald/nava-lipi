// No runtime dependencies. Execute the same plain script shipped in the reader.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {fromRTS, rtsKeys} = require('node:vm').runInNewContext(
  fs.readFileSync('rts.js','utf8') + '\n({fromRTS, rtsKeys})'
);
assert.equal(rtsKeys.size,147);
const classic = require('./classic.json');
for (const [base, key] of Object.entries(classic.consonants)) {
  assert.equal(fromRTS(key), base+'్');
  assert.equal(fromRTS(key+'a'), base);
  for (const [sign, vowel] of Object.entries(classic.signs)) {
    assert.equal(fromRTS(key+vowel),base+sign,key+vowel);
  }
}
for (const [input,expected] of Object.entries({
  'amma telugu':'అమ్మ తెలుగు', 'rAmuDu':'రాముడు','namaskAraM':'నమస్కారం',
  'ChandaM':'ఛందం', 'anka anga ancha anda amba':'అంక అంగ అంచ అంద అంబ',
  'xa kra SrI':'క్ష క్ర శ్రీ', 'kaa kee koo':'కా కీ కూ', 'a@h':'అః',
  'ka\n123 తెలుగు!':'క\n123 తెలుగు!', 'ka_i':'కఇ', 'k^a':'క్అ'
})) assert.equal(fromRTS(input),expected,input);
