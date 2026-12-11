function parseCsv(text) {
  if (typeof text !== "string" || !text.trim()) {
    throw new Error("CSV file is empty.");
  }

  const input = text.replace(/^\uFEFF/, "");
  const records = [];
  let record = [];
  let value = "";
  let quoted = false;
  let afterQuote = false;

  for (let index = 0; index < input.length; index += 1) {
    const char = input[index];
    if (quoted) {
      if (char === '"' && input[index + 1] === '"') {
        value += '"';
        index += 1;
      } else if (char === '"') {
        quoted = false;
        afterQuote = true;
      } else {
        value += char;
      }
      continue;
    }

    if (afterQuote && char !== "," && char !== "\n" && char !== "\r" && !/\s/.test(char)) {
      throw new Error("CSV contains unexpected text after a quoted field.");
    }
    if (char === '"' && value.length === 0 && !afterQuote) quoted = true;
    else if (char === '"') throw new Error("CSV contains a quote in an unquoted field.");
    else if (char === ",") {
      record.push(value);
      value = "";
      afterQuote = false;
    } else if (char === "\n" || char === "\r") {
      if (char === "\r" && input[index + 1] === "\n") index += 1;
      record.push(value);
      if (record.some((cell) => cell.trim() !== "")) records.push(record);
      record = [];
      value = "";
      afterQuote = false;
    } else if (!afterQuote) value += char;
  }

  if (quoted) throw new Error("CSV contains an unterminated quoted field.");
  record.push(value);
  if (record.some((cell) => cell.trim() !== "")) records.push(record);
  if (records.length < 2) throw new Error("CSV must contain a header and at least one data row.");

  const headers = records[0].map((header) => header.trim());
  if (headers.some((header) => !header)) throw new Error("CSV headers cannot be empty.");
  if (new Set(headers).size !== headers.length) throw new Error("CSV headers must be unique.");

  const rows = records.slice(1).map((row, rowIndex) => {
    if (row.length !== headers.length) {
      throw new Error(`Row ${rowIndex + 2} has ${row.length} fields; expected ${headers.length}.`);
    }
    return Object.fromEntries(headers.map((header, index) => [header, row[index].trim()]));
  });

  return { headers, rows };
}

function profileCsv(parsed) {
  const { headers, rows } = parsed;
  const totalCells = headers.length * rows.length;
  const columns = headers.map((name) => {
    const values = rows.map((row) => row[name]);
    const present = values.filter((value) => value !== "");
    const numeric = present.length > 0 && present.every((value) => Number.isFinite(Number(value)));
    const boolean = present.length > 0 && present.every((value) => /^(true|false)$/i.test(value));
    let stats;
    if (numeric) {
      const sorted = present.map(Number).sort((left, right) => left - right);
      const middle = Math.floor(sorted.length / 2);
      stats = {
        min: sorted[0],
        max: sorted[sorted.length - 1],
        mean: sorted.reduce((sum, number) => sum + number, 0) / sorted.length,
        median: sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2,
      };
    }
    return {
      name,
      type: numeric ? "number" : boolean ? "boolean" : "text",
      missing: values.length - present.length,
      unique: new Set(present).size,
      examples: [...new Set(present)].slice(0, 5),
      ...(stats ? { stats } : {}),
    };
  });
  const duplicateRows = rows.length - new Set(rows.map((row) => JSON.stringify(headers.map((key) => row[key])))).size;
  const missingCells = columns.reduce((sum, column) => sum + column.missing, 0);

  return {
    rowCount: rows.length,
    columnCount: headers.length,
    columns,
    preview: rows.slice(0, 10),
    quality: {
      completeness: totalCells ? Number((((totalCells - missingCells) / totalCells) * 100).toFixed(1)) : 100,
      missingCells,
      duplicateRows,
      issueCount: missingCells + duplicateRows,
    },
  };
}

module.exports = { parseCsv, profileCsv };
