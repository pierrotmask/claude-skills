const { createStore } = require('./store');
const { createUndo } = require('./undo');

function createApp(items) {
  const store = createStore(items);
  const history = createUndo(store);
  return {
    items: () => store.get().items,
    add(name) {
      const s = store.get();
      store.set({ ...s, items: [...s.items, { name, done: false }] });
    },
    toggle(index) {
      const s = store.get();
      const item = s.items[index];
      if (!item) return;
      item.done = !item.done;
      store.set({ ...s, items: s.items });
    },
    remove(index) {
      const s = store.get();
      store.set({ ...s, items: s.items.filter((_, i) => i !== index) });
    },
    undo: () => history.undo(),
  };
}

module.exports = { createApp };
