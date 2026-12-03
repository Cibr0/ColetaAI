const test = require('node:test');
const assert = require('node:assert');

process.env.CONFIDENCE_THRESHOLD = '0.70';
process.env.REVIEW_THRESHOLD = '0.40';
const { decidir } = require('../src/services/iaService');

test('aprova acima do limiar', () => assert.equal(decidir(0.9), 'APROVADA'));
test('limiar exato aprova', () => assert.equal(decidir(0.7), 'APROVADA'));
test('zona cinza vai para revisão', () => assert.equal(decidir(0.55), 'EM_REVISAO'));
test('rejeita abaixo do limiar de revisão', () => assert.equal(decidir(0.1), 'REJEITADA'));
