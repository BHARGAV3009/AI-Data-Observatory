function answerDatasetQuestion(dataset, question) {
  const normalized = typeof question === "string" ? question.trim().toLowerCase() : "";
  if (normalized.length < 3 || normalized.length > 300) {
    throw new Error("Ask a question between 3 and 300 characters long.");
  }
  const column = dataset.columns.find((item) => normalized.includes(item.name.toLowerCase()));

  if (/\b(rows?|records?|observations?|entries?)\b/.test(normalized)) {
    return { answer: `This dataset contains ${dataset.rowCount.toLocaleString()} rows.`, evidence: { rows: dataset.rowCount } };
  }
  if (/\b(how many|number of|count|total)\b/.test(normalized) && /\b(column|field)\b/.test(normalized)) {
    return { answer: `This dataset has ${dataset.columnCount} columns.`, evidence: { columns: dataset.columnCount } };
  }
  if (/\b(duplicate|duplicated)\b/.test(normalized)) {
    const count = dataset.quality.duplicateRows;
    return { answer: `I found ${count.toLocaleString()} exact duplicate row${count === 1 ? "" : "s"}.`, evidence: { duplicateRows: count } };
  }
  if (/\bmissing|null|empty\b/.test(normalized)) {
    if (column) return { answer: `Column “${column.name}” has ${column.missing.toLocaleString()} missing value${column.missing === 1 ? "" : "s"}.`, evidence: { column: column.name, missing: column.missing } };
    return { answer: `The dataset has ${dataset.quality.missingCells.toLocaleString()} missing cells in total.`, evidence: { missingCells: dataset.quality.missingCells } };
  }
  if (/\b(numeric|number) columns?\b|\bcolumns?\b.*\b(numeric|number)\b/.test(normalized)) {
    const names = dataset.columns.filter((item) => item.type === "number").map((item) => item.name);
    return { answer: names.length ? `Numeric columns: ${names.join(", ")}.` : "No numeric columns were detected.", evidence: { numericColumns: names } };
  }
  if (/\b(unique|distinct)\b/.test(normalized) && column) {
    return { answer: `Column “${column.name}” has ${column.unique.toLocaleString()} distinct non-empty values.`, evidence: { column: column.name, unique: column.unique } };
  }

  if (column?.stats) {
    const key = /\b(mean|average)\b/.test(normalized) ? "mean"
      : /\bmedian\b/.test(normalized) ? "median"
      : /\b(maximum|max|highest|largest)\b/.test(normalized) ? "max"
      : /\b(minimum|min|lowest|smallest)\b/.test(normalized) ? "min"
      : null;
    if (key) {
      const value = column.stats[key];
      return { answer: `${key[0].toUpperCase()}${key.slice(1)} ${column.name}: ${Number(value.toPrecision(6))}.`, evidence: { column: column.name, statistic: key, value } };
    }
  }

  return {
    answer: "I can answer questions about row and column counts, missing values, exact duplicates, numeric columns, distinct values, and numeric min, max, mean, or median. Try naming a column.",
    evidence: null,
  };
}

module.exports = { answerDatasetQuestion };
