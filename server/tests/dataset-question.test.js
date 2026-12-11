const test = require("node:test");
const assert = require("node:assert/strict");
const { answerDatasetQuestion } = require("../lib/dataset-question");

const dataset = {
  rowCount: 3,
  columnCount: 2,
  quality: { duplicateRows: 1, missingCells: 2 },
  columns: [
    { name: "amount", type: "number", missing: 1, unique: 2, stats: { min: 2, max: 8, mean: 5, median: 5 } },
    { name: "city", type: "text", missing: 1, unique: 2 },
  ],
};

test("answers profile facts with evidence", () => {
  assert.equal(answerDatasetQuestion(dataset, "How many rows are there?").evidence.rows, 3);
  assert.equal(answerDatasetQuestion(dataset, "How many missing values in city?").evidence.missing, 1);
  assert.equal(answerDatasetQuestion(dataset, "What is the average amount?").evidence.value, 5);
  assert.deepEqual(answerDatasetQuestion(dataset, "Which columns are numeric?").evidence.numericColumns, ["amount"]);
});

test("does not invent unsupported answers and validates question length", () => {
  assert.equal(answerDatasetQuestion(dataset, "Will sales increase next month?").evidence, null);
  assert.throws(() => answerDatasetQuestion(dataset, "?"), /between 3 and 300/);
});
