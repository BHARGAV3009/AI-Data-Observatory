const test = require("node:test");
const assert = require("node:assert/strict");
const { runAnomalyScan } = require("../routes/datasets");

test("Python worker returns persisted-scan fields for a numeric CSV", { skip: !process.env.ML_PYTHON }, async () => {
  const rows = Array.from({ length: 29 }, () => "0,0");
  rows.push("100,-100");
  const result = await runAnomalyScan(`x,y\n${rows.join("\n")}\n`, ["x", "y"], process.env.ML_PYTHON);
  assert.equal(result.rowsScanned, 30);
  assert.deepEqual(result.columns, ["x", "y"]);
  assert.ok(result.anomalyCount >= 1);
  assert.equal(result.sampleAnomalies[0].rowNumber, 31);
});
