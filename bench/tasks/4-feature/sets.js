const KG_PER_LB = 0.45359237;

function toKg(weight, unit = 'kg') {
  return unit === 'lb' ? weight * KG_PER_LB : weight;
}

function round1(n) {
  return Math.round(n * 10) / 10;
}

module.exports = { toKg, round1 };
