function pad(n) { return String(n).padStart(2, '0'); }

function weekKey(date) {
  const d = date;
  d.setDate(d.getDate() - d.getDay() + 1);
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

module.exports = { weekKey };
