const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const {prepareWriter,protectWords} = vm.runInNewContext(
  ['../rts.js','mixed.js'].map(s=>fs.readFileSync(path.join(__dirname,s),'utf8')).join('\n')+
  '\n({prepareWriter,protectWords})');
for (const [input,output] of [
  ['amma `OpenAI telugu','అమ్మ OpenAI తెలుగు'],
  ['`New `York, sIta!','New York, సీత!'],
  ['₹250.50 & #12','₹250.50 & #12'],
  ['nA pEru `Dileep.','నా పేరు Dileep.'],
  ['a@h a@M','అః అఁ'],
  ['an^ka a_i','అన్క అఇ'],
  ['namaskaaram','నమస్కారమ్'],
  ['sIta  hello+1@example.org\nhttps://example.org/a_b?q=1&lang=te','సీత  hello+1@example.org\nhttps://example.org/a_b?q=1&lang=te'],
  ['తెలుగు www.example.org','తెలుగు www.example.org']
]) {
  const result = prepareWriter(input);
  assert.equal(result.unicode,output,input);
  assert.equal(prepareWriter(result.rts).unicode,output);
}
assert.equal(prepareWriter('shree namaskaaram `Sam',true).unicode,'శ్రీ నమస్కారం Sam');
assert.equal(protectWords('New  York\n`Delhi'),'`New  `York\n`Delhi');
assert.equal(prepareWriter('https://example.org').rts,'`https://example.org');
