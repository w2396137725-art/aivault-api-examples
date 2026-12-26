// Loaded before client.mjs, only by the offline test suite.
const fs = require('node:fs');
const assert = require('node:assert/strict');
require('node:net').Socket.prototype.connect = () => { throw Error('Sockets disabled'); };

globalThis.fetch = async function (url, options) {
  assert.equal(options.redirect, 'manual');
  assert.ok(options.signal);
  assert.equal(options.headers.Authorization, 'Bearer offline-test-only');
  assert.equal(options.method || 'GET', options.body ? 'POST' : 'GET');
  const body = options.body ? JSON.parse(options.body) : null;
  fs.appendFileSync(process.env.TRACE, JSON.stringify({ url, body }) + '\n');
  const bytes = Buffer.from(process.env.REPLY);
  const stream = new ReadableStream({
    start(controller) {
      for (const byte of bytes) controller.enqueue(Uint8Array.of(byte));
      controller.close();
    },
  });
  return new Response(stream, {
    status: Number(process.env.STATUS),
    headers: { Location: 'https://invalid.example/' },
  });
};
