// 一覧の状態を持つ。変えるたびに、登録された相手に知らせる。
function createStore(items = []) {
  let state = { items: items.map((i) => ({ ...i })), version: 0 };
  const listeners = [];
  return {
    get: () => state,
    on: (fn) => listeners.push(fn),
    set(next) {
      const prev = state;
      state = { ...next, version: prev.version + 1 };
      listeners.forEach((fn) => fn(prev, state));
    },
    replace(next) {
      state = { ...next };
    },
  };
}

module.exports = { createStore };
