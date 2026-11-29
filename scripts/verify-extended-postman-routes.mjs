import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const directory = 'postman/';
const defaults = [
  'OrgResource-Extended-C3-28-Operations.postman_collection.json',
  'OrgResource-Extended-C6a-Reporting.postman_collection.json',
  'OrgResource-Extended-V7-Supplementary.postman_collection.json',
].map(file => directory + file);

function json(file) {
  return JSON.parse(readFileSync(resolve(file), 'utf8').replace(/^\uFEFF/, ''));
}

function signature(method, url) {
  const raw = typeof url === 'string' ? url : url?.raw;
  const route = raw?.replace(/^(?:\{\{baseUrl\}\}|https?:\/\/[^/]+)(?=\/)/, '').split(/[?#]/, 1)[0];
  if (!/^[A-Z]+$/.test(method) || !route?.startsWith('/')) {
    throw new Error('Invalid method or absolute request path');
  }
  const segments = route.split('/').slice(1).map(segment => {
    if (/^(?:\{\{[A-Za-z][\w-]*\}\}|\{[A-Za-z][\w-]*\}|:[A-Za-z][\w-]*)$/.test(segment)) return '{}';
    if (!/^[A-Za-z0-9_-]+$/.test(segment)) throw new Error('Invalid or non-variable route segment: ' + segment);
    return segment;
  });
  return method + ' /' + segments.join('/');
}

function* requests(item) {
  if (!Array.isArray(item)) throw new Error('A collection folder must contain an item array');
  for (const child of item) {
    if (child.item) yield* requests(child.item);
    else if (child.request) yield child.request;
    else throw new Error('Collection item has no request or folder: ' + child.name);
  }
}

function coverage(inventoryFile, files) {
  const inventory = json(inventoryFile);
  if (!Array.isArray(inventory.routes) || inventory.expected_route_count !== inventory.routes.length) {
    throw new Error('Route inventory count does not match its declared count');
  }
  const expected = new Set(inventory.routes.map(row => signature(row.verb, row.path)));
  if (expected.size !== inventory.routes.length) throw new Error('Route inventory contains duplicate normalized routes');

  const defined = new Set();
  let requestCount = 0;
  for (const file of files) {
    for (const request of requests(json(file).item)) {
      requestCount++;
      defined.add(signature(request.method, request.url));
    }
  }
  const missing = [...expected].filter(route => !defined.has(route)).sort();
  const unexpected = [...defined].filter(route => !expected.has(route)).sort();
  console.log('Postman request definitions: ' + expected.size + ' expected routes, ' + defined.size
    + ' distinct definitions from ' + requestCount + ' requests.');
  for (const route of missing) console.error('Missing: ' + route);
  for (const route of unexpected) console.error('Unexpected: ' + route);
  if (missing.length || unexpected.length) process.exitCode = 1;
}

const args = process.argv.slice(2);
if (args.length === 1 || args.includes('--help')) {
  console.error('Run from the repository root. Usage: node scripts/verify-extended-postman-routes.mjs [inventory.json collection.json ...]');
  process.exitCode = args.includes('--help') ? 0 : 1;
} else {
  try {
    coverage(args[0] ?? 'evidence/C8/C8_ROUTE_INVENTORY.json', args.length > 0 ? args.slice(1) : defaults);
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
