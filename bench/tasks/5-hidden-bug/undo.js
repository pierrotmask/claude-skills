// 変わる前の状態を覚えておき、1 つずつ戻す。
function createUndo(store, limit = 50) {
  const past = [];
  store.on((prev) => {
    const last = past[past.length - 1];
    if (last && last.items.length === prev.items.length) past.pop();
    past.push({ ...prev });
    if (past.length > limit) past.shift();
  });
  return {
    undo() {
      const prev = past.pop();
      if (!prev) return false;
      store.replace(prev);
      return true;
    },
    size: () => past.length,
  };
}

module.exports = { createUndo };
