const KEY = 'weightApp';

function load(storage) {
  const raw = storage.getItem(KEY);
  if (!raw) return { records: [], goal: null };
  return JSON.parse(raw);
}

module.exports = { load, KEY };
