const test = require("node:test");
const assert = require("node:assert/strict");
const { forecastSeries } = require("../lib/forecast");

const trend = {
  headers: ["day", "sales"],
  rows: Array.from({ length: 20 }, (_, index) => ({ day: String(index + 1), sales: String(5 + 2 * index) })),
};

test("forecasts a numeric linear trend at the observed cadence", () => {
  const result = forecastSeries(trend, "day", "sales", 3);
  assert.deepEqual(result.predictions, [
    { time: 21, value: 45 },
    { time: 22, value: 47 },
    { time: 23, value: 49 },
  ]);
  assert.equal(result.observationsUsed, 20);
  assert.equal(result.holdout.observations, 4);
  assert.equal(result.holdout.linearTrendMae, 0);
  assert.ok(result.holdout.lastValueBaselineMae > 0);
});

test("accepts ISO date columns and rejects invalid horizons or sparse data", () => {
  const dated = {
    headers: ["date", "measure"],
    rows: Array.from({ length: 15 }, (_, index) => ({ date: `2026-01-${String(index + 1).padStart(2, "0")}`, measure: String(index) })),
  };
  const result = forecastSeries(dated, "date", "measure", 1);
  assert.equal(result.predictions[0].time, "2026-01-16T00:00:00.000Z");
  assert.throws(() => forecastSeries(trend, "day", "sales", 31), /between 1 and 30/);
  assert.throws(() => forecastSeries({ ...trend, rows: trend.rows.slice(0, 14) }, "day", "sales", 1), /15 valid/);
});

test("preserves calendar-month cadence in date forecasts", () => {
  const monthly = {
    headers: ["month", "orders"],
    rows: Array.from({ length: 24 }, (_, index) => {
      const month = new Date(Date.UTC(2025, index, 1)).toISOString().slice(0, 10);
      return { month, orders: String(100 + index * 5) };
    }),
  };
  const result = forecastSeries(monthly, "month", "orders", 3);
  assert.deepEqual(result.predictions.map((point) => point.time), [
    "2027-01-01T00:00:00.000Z",
    "2027-02-01T00:00:00.000Z",
    "2027-03-01T00:00:00.000Z",
  ]);
});
