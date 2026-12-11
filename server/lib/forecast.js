function parseTime(value) {
  const trimmed = value.trim();
  if (!trimmed) return null;
  const numeric = Number(trimmed);
  if (Number.isFinite(numeric)) return { value: numeric, kind: "number" };
  if (!/^\d{4}-\d{2}-\d{2}/.test(trimmed)) return null;
  const timestamp = Date.parse(trimmed);
  return Number.isFinite(timestamp) ? { value: timestamp, kind: "date" } : null;
}

function inferMonthlyCadence(points) {
  const dates = points.map((point) => new Date(point.time));
  const dayNumbers = dates.map((date) => date.getUTCDate());
  const sameDay = dayNumbers.every((day) => day === dayNumbers[0]);
  const allMonthEnds = dates.every((date) => {
    const lastDay = new Date(Date.UTC(date.getUTCFullYear(), date.getUTCMonth() + 1, 0)).getUTCDate();
    return date.getUTCDate() === lastDay;
  });
  if (!sameDay && !allMonthEnds) return null;

  const monthNumbers = dates.map((date) => date.getUTCFullYear() * 12 + date.getUTCMonth());
  const gaps = monthNumbers.slice(1).map((month, index) => month - monthNumbers[index]);
  if (gaps.some((gap) => gap <= 0)) return null;
  gaps.sort((left, right) => left - right);

  return {
    months: gaps[Math.floor(gaps.length / 2)],
    day: dayNumbers[0],
    monthEnd: allMonthEnds,
  };
}

function addCalendarMonths(timestamp, monthOffset, cadence) {
  const current = new Date(timestamp);
  const monthStart = new Date(Date.UTC(current.getUTCFullYear(), current.getUTCMonth() + monthOffset, 1));
  const lastDay = new Date(Date.UTC(monthStart.getUTCFullYear(), monthStart.getUTCMonth() + 1, 0)).getUTCDate();
  const day = cadence.monthEnd ? lastDay : Math.min(cadence.day, lastDay);
  monthStart.setUTCDate(day);
  return monthStart.getTime();
}

function forecastSeries(parsed, timeColumn, targetColumn, horizon) {
  const { headers, rows } = parsed;
  if (!headers.includes(timeColumn) || !headers.includes(targetColumn) || timeColumn === targetColumn) {
    throw new Error("Choose distinct time and numeric value columns from this dataset.");
  }
  if (!Number.isInteger(horizon) || horizon < 1 || horizon > 30) {
    throw new Error("Forecast horizon must be between 1 and 30.");
  }

  let kind = null;
  const points = [];
  for (const row of rows) {
    const time = parseTime(row[timeColumn]);
    const value = row[targetColumn].trim() === "" ? NaN : Number(row[targetColumn]);
    if (!time || !Number.isFinite(value)) continue;
    if (kind && time.kind !== kind) throw new Error("Time column must use one consistent numeric or ISO date format.");
    kind = time.kind;
    points.push({ time: time.value, value });
  }
  points.sort((left, right) => left.time - right.time);
  if (points.length < 15) throw new Error("At least 15 valid time/value observations are required for a holdout check.");

  const gaps = points.slice(1).map((point, index) => point.time - points[index].time).filter((gap) => gap > 0).sort((a, b) => a - b);
  if (!gaps.length) throw new Error("Time column must contain at least two distinct values.");
  const step = gaps[Math.floor(gaps.length / 2)];
  const monthlyCadence = kind === "date" ? inferMonthlyCadence(points) : null;
  const fitLine = (trainingPoints) => {
    const origin = trainingPoints[0].time;
    const x = trainingPoints.map((point) => point.time - origin);
    const meanX = x.reduce((sum, value) => sum + value, 0) / x.length;
    const meanY = trainingPoints.reduce((sum, point) => sum + point.value, 0) / trainingPoints.length;
    const denominator = x.reduce((sum, value) => sum + (value - meanX) ** 2, 0);
    if (!denominator) throw new Error("Time column must contain at least two distinct training values.");
    const slope = x.reduce((sum, value, index) => sum + (value - meanX) * (trainingPoints[index].value - meanY), 0) / denominator;
    const intercept = meanY - slope * meanX;
    return (time) => intercept + slope * (time - origin);
  };

  const holdoutCount = Math.max(2, Math.ceil(points.length * 0.2));
  const trainingPoints = points.slice(0, -holdoutCount);
  const holdoutPoints = points.slice(-holdoutCount);
  const holdoutLine = fitLine(trainingPoints);
  const holdoutMae = holdoutPoints.reduce((sum, point) => sum + Math.abs(point.value - holdoutLine(point.time)), 0) / holdoutCount;
  const naiveMae = holdoutPoints.reduce((sum, point) => sum + Math.abs(point.value - trainingPoints.at(-1).value), 0) / holdoutCount;

  const predict = fitLine(points);

  const predictions = Array.from({ length: horizon }, (_, index) => {
    const futureTime = monthlyCadence
      ? addCalendarMonths(points[points.length - 1].time, monthlyCadence.months * (index + 1), monthlyCadence)
      : points[points.length - 1].time + step * (index + 1);
    const predictedValue = predict(futureTime);
    return {
      time: kind === "date" ? new Date(futureTime).toISOString() : futureTime,
      value: Number(predictedValue.toFixed(6)),
    };
  });

  return {
    method: "ordinary-least-squares-linear-trend",
    observationsUsed: points.length,
    timeColumn,
    targetColumn,
    horizon,
    holdout: {
      observations: holdoutCount,
      linearTrendMae: Number(holdoutMae.toFixed(6)),
      lastValueBaselineMae: Number(naiveMae.toFixed(6)),
    },
    predictions,
    caveat: "Exploratory linear extrapolation with no backtest or confidence interval; review assumptions before using it for decisions.",
  };
}

module.exports = { forecastSeries };
