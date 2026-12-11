const test = require("node:test");
const assert = require("node:assert/strict");
const { parseCsv, profileCsv } = require("../lib/csv");

test("parses quoted commas, escaped quotes, and CRLF rows", () => {
  const parsed = parseCsv('name,note,value\r\nAda,"hello, ""world""",3\r\nLin,,4\r\n');
  assert.equal(parsed.rows.length, 2);
  assert.equal(parsed.rows[0].note, 'hello, "world"');
  assert.equal(parsed.rows[1].note, "");
});

test("profiles missing cells, duplicates, types, and preview", () => {
  const profile = profileCsv(parseCsv("id,amount,region\n1,3.5,east\n2,,west\n2,,west\n"));
  assert.equal(profile.rowCount, 3);
  assert.equal(profile.columnCount, 3);
  assert.equal(profile.quality.missingCells, 2);
  assert.equal(profile.quality.duplicateRows, 1);
  assert.equal(profile.quality.completeness, 77.8);
  assert.equal(profile.columns[1].type, "number");
});

test("rejects malformed schemas and rows", () => {
  assert.throws(() => parseCsv("a,a\n1,2"), /unique/);
  assert.throws(() => parseCsv("a,b\n1"), /expected 2/);
  assert.throws(() => parseCsv('a\n"unterminated'), /unterminated/);
  assert.throws(() => parseCsv('a\n"quoted"tail'), /after a quoted/);
  assert.throws(() => parseCsv('a\nun"quoted'), /quote in an unquoted/);
});
