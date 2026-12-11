const test = require("node:test");
const assert = require("node:assert/strict");
const { validateFraudResult } = require("../lib/fraud");

const validResult = {
  modelName: "balanced_hist_gradient_boosting",
  modelVersion: "fraud-v1",
  featureColumns: ["V1", "Amount"],
  rowsScored: 4,
  flaggedCount: 1,
  flaggedRate: 25,
  threshold: 0.7,
  topCandidates: [{ rowNumber: 5, modelScore: 0.9 }],
  caveat: "Review only.",
};

test("validates and returns safe fraud scan fields", () => {
  assert.deepEqual(validateFraudResult(validResult), validResult);
});

test("rejects malformed fraud service responses", () => {
  assert.throws(() => validateFraudResult({ ...validResult, flaggedCount: 5 }), /invalid flagged count/);
  assert.throws(() => validateFraudResult({ ...validResult, topCandidates: [{ rowNumber: 1, modelScore: 0.2 }] }), /invalid review candidate/);
});
