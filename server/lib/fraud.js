function validateFraudResult(result) {
  if (!result || typeof result !== "object" || Array.isArray(result)) {
    throw new Error("The fraud service returned an invalid response.");
  }
  const isFiniteNumber = (value) => typeof value === "number" && Number.isFinite(value);
  if (typeof result.modelName !== "string" || typeof result.modelVersion !== "string") {
    throw new Error("The fraud service response is missing model identity.");
  }
  if (!Number.isInteger(result.rowsScored) || result.rowsScored < 1 || result.rowsScored > 20_000) {
    throw new Error("The fraud service returned an invalid row count.");
  }
  if (!Number.isInteger(result.flaggedCount) || result.flaggedCount < 0 || result.flaggedCount > result.rowsScored) {
    throw new Error("The fraud service returned an invalid flagged count.");
  }
  if (!isFiniteNumber(result.flaggedRate) || !isFiniteNumber(result.threshold)) {
    throw new Error("The fraud service returned invalid score metrics.");
  }
  if (!Array.isArray(result.featureColumns) || !Array.isArray(result.topCandidates) || typeof result.caveat !== "string") {
    throw new Error("The fraud service response is incomplete.");
  }
  const topCandidates = result.topCandidates.slice(0, 50).map((candidate) => {
    if (!Number.isInteger(candidate.rowNumber) || candidate.rowNumber < 2 || !isFiniteNumber(candidate.modelScore)) {
      throw new Error("The fraud service returned an invalid review candidate.");
    }
    return { rowNumber: candidate.rowNumber, modelScore: candidate.modelScore };
  });
  return {
    modelName: result.modelName,
    modelVersion: result.modelVersion,
    featureColumns: result.featureColumns.filter((column) => typeof column === "string").slice(0, 100),
    rowsScored: result.rowsScored,
    flaggedCount: result.flaggedCount,
    flaggedRate: result.flaggedRate,
    threshold: result.threshold,
    topCandidates,
    caveat: result.caveat.slice(0, 500),
  };
}

module.exports = { validateFraudResult };
