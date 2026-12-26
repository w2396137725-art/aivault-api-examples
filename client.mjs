// Node.js 18+ · node client.mjs models|chat|stream|compare|vision [image]
import { open, stat } from 'node:fs/promises';

const GLOBAL = 'https://api.aivessio.com/v1';
const RUSSIA = 'https://ru-api.aivessio.com/v1';
const LIMIT = 1024 * 1024;
const PROMPT = 'Explain HTTP 429 in one sentence.';
const base = process.env.AIVAULT_BASE_URL ?? GLOBAL;
const key = process.env.AIVAULT_API_KEY;
class ExampleError extends Error {}

async function imageContent(path) {
  const info = await stat(path);
  if (!info.isFile() || info.size > LIMIT) {
    throw new ExampleError('Choose a local PNG or JPEG up to 1 MiB.');
  }
  const image = await open(path, 'r');
  try {
    const data = await image.readFile();
    if (data.length > LIMIT) throw new ExampleError('Image exceeds 1 MiB.');
    const header = data.subarray(0, 8).toString('hex');
    let mime;
    if (header === '89504e470d0a1a0a') mime = 'image/png';
    else if (header.startsWith('ffd8ff')) mime = 'image/jpeg';
    else throw new ExampleError('Expected PNG or JPEG bytes.');
    const url = 'data:' + mime + ';base64,' + data.toString('base64');
    return [
      { type: 'text', text: 'Describe this image in one sentence.' },
      { type: 'image_url', image_url: { url } },
    ];
  } finally {
    await image.close();
  }
}

async function* streamText(body) {
  // Keep both unfinished UTF-8 sequences and unfinished SSE lines between reads.
  const decoder = new TextDecoder('utf-8', { fatal: true });
  let partial = '';
  const fields = [];
  for await (const bytes of body) {
    const lines = (partial + decoder.decode(bytes, { stream: true })).split('\n');
    partial = lines.pop();
    for (const raw of lines) {
      const line = raw.replace(/\r$/, '');
      if (line.startsWith('data:')) {
        fields.push(line.slice(5).trimStart());
      } else if (!line && fields.length) {
        const payload = fields.join('\n');
        fields.length = 0;
        if (payload.trim() === '[DONE]') return;
        const event = JSON.parse(payload);
        if ('error' in event) throw new ExampleError('Stream reported an error.');
        const text = event.choices?.[0]?.delta?.content;
        if (typeof text === 'string') yield text;
      }
    }
  }
  throw new ExampleError('Incomplete stream. Missing [DONE].');
}

async function request(model, content, stream = false) {
  const headers = { Authorization: 'Bearer ' + key };
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 45_000);
  const options = { headers, signal: controller.signal, redirect: 'manual' };
  if (model) {
    headers['Content-Type'] = 'application/json';
    options.method = 'POST';
    options.body = JSON.stringify({
      model, messages: [{ role: 'user', content }], max_tokens: 256, stream,
    });
  }
  try {
    const response = await fetch(base + (model ? '/chat/completions' : '/models'), options);
    if (!response.ok) {
      throw new ExampleError('HTTP ' + response.status + '. Response body omitted.');
    }
    if (stream) {
      for await (const text of streamText(response.body)) process.stdout.write(text);
      console.log();
    } else {
      const result = await response.json();
      if (!model) {
        for (const item of result.data) console.log(item.id);
      } else {
        const text = result.choices[0].message.content;
        if (typeof text !== 'string') throw new ExampleError('Expected a text response.');
        console.log(text);
      }
    }
  } finally {
    clearTimeout(timer);
    controller.abort();
  }
}

async function main(args) {
  const [mode, path] = args;
  const noFile = ['models', 'chat', 'stream', 'compare'].includes(mode);
  if (!(noFile && args.length === 1) && !(mode === 'vision' && args.length === 2)) {
    throw new ExampleError('Usage: node client.mjs models|chat|stream|compare|vision [image]');
  }
  if (![GLOBAL, RUSSIA].includes(base)) throw new ExampleError('Unsupported AIVAULT_BASE_URL.');
  if (!key || /[^!-~]/.test(key)) throw new ExampleError('Set a valid AIVAULT_API_KEY.');
  if (mode === 'models') return request();

  const models = [process.env.AIVAULT_MODEL];
  if (mode === 'compare') models.push(process.env.AIVAULT_MODEL_2);
  if (models.some(id => !id || /[^A-Za-z0-9_./:@+-]/.test(id))) {
    throw new ExampleError('Set AIVAULT_MODEL and, for compare, AIVAULT_MODEL_2.');
  }
  if (models[0] === models[1]) throw new ExampleError('Use two different model IDs.');
  const content = mode === 'vision' ? await imageContent(path) : PROMPT;
  for (const model of models) {
    if (mode === 'compare') console.log('[' + model + ']');
    await request(model, content, mode === 'stream');
  }
}

main(process.argv.slice(2)).catch(error => {
  console.error(error instanceof ExampleError ? error.message
    : 'Request, image read, or response decoding failed. Details omitted.');
  process.exitCode = 1;
});
