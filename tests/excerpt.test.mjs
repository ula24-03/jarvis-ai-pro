import assert from 'node:assert/strict';
import test from 'node:test';
import { excerpt } from '../jarvis/static/excerpt.mjs';

test('a late selection is used instead of the document prefix', () => {
    assert.equal(excerpt('ignore this, take me', 13, 20, 850), 'take me');
});
test('a cursor uses the beginning and keeps whole Unicode characters', () => {
    assert.equal(excerpt('x🧪y', 2, 2, 2), 'x🧪');
});
test('whitespace selection does not pull in the surrounding document', () => {
    assert.equal(excerpt('private   private', 7, 10, 850), '   ');
});
