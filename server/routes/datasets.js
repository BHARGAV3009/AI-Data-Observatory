const express = require("express");
const fs = require("node:fs/promises");
const path = require("node:path");
const { randomUUID } = require("node:crypto");
const { spawn } = require("node:child_process");
const mongoose = require("mongoose");
const Dataset = require("../models/Dataset");
const AnomalyRun = require("../models/AnomalyRun");
const ForecastRun = require("../models/ForecastRun");
const FraudRun = require("../models/FraudRun");
const { requireAuth } = require("../middleware/requireAuth");
const { parseCsv, profileCsv } = require("../lib/csv");
const { forecastSeries } = require("../lib/forecast");
const { answerDatasetQuestion } = require("../lib/dataset-question");
const { validateFraudResult } = require("../lib/fraud");

const router = express.Router();
const uploadDir = path.resolve(__dirname, "../uploads");
router.use(requireAuth);

function serialize(dataset) {
  return {
    id: dataset.id,
    name: dataset.name,
    rowCount: dataset.rowCount,
    columnCount: dataset.columnCount,
    columns: dataset.columns,
    preview: dataset.preview,
    quality: dataset.quality,
    createdAt: dataset.createdAt,
  };
}

function runAnomalyScan(csv, columns, python = process.env.ML_PYTHON || (process.platform === "win32" ? "python" : "python3")) {
  return new Promise((resolve, reject) => {
    const script = path.resolve(__dirname, "../../ml/anomaly_scan.py");
    const child = spawn(python, [script], { stdio: ["pipe", "pipe", "pipe"] });
    let stdout = "";
    let stderr = "";
    child.stdout.setEncoding("utf8").on("data", (chunk) => { stdout += chunk; });
    child.stderr.setEncoding("utf8").on("data", (chunk) => { stderr += chunk; });
    child.on("error", () => reject(Object.assign(new Error("Python ML runtime is unavailable. Set ML_PYTHON in server/.env."), { status: 503 })));
    child.on("close", (code) => {
      if (code !== 0) return reject(Object.assign(new Error(stderr.trim() || "The anomaly scan failed."), { status: 422 }));
      try { return resolve(JSON.parse(stdout)); }
      catch { return reject(new Error("The ML worker returned an invalid response.")); }
    });
    child.stdin.end(JSON.stringify({ csv, columns }));
  });
}

router.get("/", async (req, res, next) => {
  try {
    const datasets = await Dataset.find({ owner: req.user.id }).sort({ createdAt: -1 }).limit(100);
    res.json({ datasets: datasets.map(serialize) });
  } catch (error) { next(error); }
});

router.post("/", express.text({ type: ["text/csv", "application/csv"], limit: "10mb" }), async (req, res, next) => {
  let savedPath;
  try {
    if (typeof req.body !== "string") return res.status(415).json({ error: "Send the file as text/csv." });
    const originalName = decodeURIComponent(req.get("x-file-name") || "dataset.csv");
    if (path.extname(originalName).toLowerCase() !== ".csv") return res.status(415).json({ error: "Only CSV files are supported." });
    const parsed = parseCsv(req.body);
    const profile = profileCsv(parsed);
    const storageName = `${randomUUID()}.csv`;
    await fs.mkdir(uploadDir, { recursive: true });
    savedPath = path.join(uploadDir, storageName);
    await fs.writeFile(savedPath, req.body, { flag: "wx" });
    const dataset = await Dataset.create({
      owner: req.user.id,
      name: path.basename(originalName, ".csv").slice(0, 255) || "Dataset",
      storageName,
      rowCount: profile.rowCount,
      columnCount: profile.columnCount,
      columns: profile.columns,
      preview: profile.preview,
      quality: profile.quality,
      byteSize: Buffer.byteLength(req.body, "utf8"),
    });
    return res.status(201).json({ dataset: serialize(dataset) });
  } catch (error) {
    if (savedPath) await fs.unlink(savedPath).catch(() => {});
    if (error instanceof SyntaxError || error.message.startsWith("CSV ") || error.message.startsWith("Row ")) {
      return res.status(400).json({ error: error.message });
    }
    return next(error);
  }
});

router.get("/:id", async (req, res, next) => {
  try {
    if (!mongoose.isValidObjectId(req.params.id)) return res.status(404).json({ error: "Dataset not found." });
    const dataset = await Dataset.findOne({ _id: req.params.id, owner: req.user.id });
    if (!dataset) return res.status(404).json({ error: "Dataset not found." });
    return res.json({ dataset: serialize(dataset) });
  } catch (error) { return next(error); }
});

router.get("/:id/report", async (req, res, next) => {
  try {
    if (!mongoose.isValidObjectId(req.params.id)) return res.status(404).json({ error: "Dataset not found." });
    const dataset = await Dataset.findOne({ _id: req.params.id, owner: req.user.id });
    if (!dataset) return res.status(404).json({ error: "Dataset not found." });
    const safeName = dataset.name.replace(/[^a-z0-9_-]/gi, "_").slice(0, 80) || "dataset";
    res.attachment(`${safeName}-report.json`);
    return res.json({
      generatedAt: new Date().toISOString(),
      dataset: serialize(dataset),
      caveat: "Completeness and duplicate counts are structural checks; accuracy and business validity require domain rules.",
    });
  } catch (error) { return next(error); }
});

router.post("/:id/questions", async (req, res, next) => {
  try {
    if (!mongoose.isValidObjectId(req.params.id)) return res.status(404).json({ error: "Dataset not found." });
    const dataset = await Dataset.findOne({ _id: req.params.id, owner: req.user.id }).select("rowCount columnCount quality columns");
    if (!dataset) return res.status(404).json({ error: "Dataset not found." });
    try { return res.json(answerDatasetQuestion(dataset, req.body.question)); }
    catch (error) { return res.status(400).json({ error: error.message }); }
  } catch (error) { return next(error); }
});

router.post("/:id/anomalies", async (req, res, next) => {
  try {
    if (!mongoose.isValidObjectId(req.params.id)) return res.status(404).json({ error: "Dataset not found." });
    const dataset = await Dataset.findOne({ _id: req.params.id, owner: req.user.id });
    if (!dataset) return res.status(404).json({ error: "Dataset not found." });
    const columns = Array.isArray(req.body.columns) ? req.body.columns : [];
    if (columns.length < 2 || columns.length > 100 || columns.some((column) => typeof column !== "string")) {
      return res.status(400).json({ error: "Choose between 2 and 100 numeric columns." });
    }
    const csv = await fs.readFile(path.join(uploadDir, dataset.storageName), "utf8");
    const result = await runAnomalyScan(csv, columns);
    const run = await AnomalyRun.create({ owner: req.user.id, dataset: dataset.id, ...result });
    return res.status(201).json({ run: { ...result, id: run.id, createdAt: run.createdAt } });
  } catch (error) {
    if (error.status) return res.status(error.status).json({ error: error.message });
    return next(error);
  }
});

router.get("/:id/anomalies", async (req, res, next) => {
  try {
    if (!mongoose.isValidObjectId(req.params.id)) return res.status(404).json({ error: "Dataset not found." });
    const dataset = await Dataset.findOne({ _id: req.params.id, owner: req.user.id }).select("_id");
    if (!dataset) return res.status(404).json({ error: "Dataset not found." });
    const runs = await AnomalyRun.find({ dataset: dataset.id, owner: req.user.id }).sort({ createdAt: -1 }).limit(20);
    return res.json({ runs: runs.map((run) => ({
      id: run.id,
      columns: run.columns,
      rowsScanned: run.rowsScanned,
      anomalyCount: run.anomalyCount,
      anomalyRate: run.anomalyRate,
      sampleAnomalies: run.sampleAnomalies,
      caveat: run.caveat,
      createdAt: run.createdAt,
    })) });
  } catch (error) { return next(error); }
});

router.post("/:id/fraud-scans", async (req, res, next) => {
  try {
    if (!mongoose.isValidObjectId(req.params.id)) return res.status(404).json({ error: "Dataset not found." });
    const dataset = await Dataset.findOne({ _id: req.params.id, owner: req.user.id });
    if (!dataset) return res.status(404).json({ error: "Dataset not found." });

    const baseUrl = process.env.FRAUD_SERVICE_URL || "http://127.0.0.1:8001";
    let response;
    try {
      response = await fetch(`${baseUrl}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ fileName: dataset.storageName }),
        signal: AbortSignal.timeout(90_000),
      });
    } catch {
      return res.status(503).json({ error: "Fraud model service is unavailable. Check that AIDO-ML is running and its model is trained." });
    }
    const serviceResult = await response.json().catch(() => ({}));
    if (!response.ok) {
      const message = typeof serviceResult.detail === "string" ? serviceResult.detail : "Fraud scoring failed.";
      return res.status(response.status >= 500 ? 503 : 422).json({ error: message });
    }

    let result;
    try { result = validateFraudResult(serviceResult); }
    catch (error) { return res.status(502).json({ error: error.message }); }
    const run = await FraudRun.create({ owner: req.user.id, dataset: dataset.id, ...result });
    return res.status(201).json({ run: { ...result, id: run.id, createdAt: run.createdAt } });
  } catch (error) { return next(error); }
});

router.get("/:id/fraud-scans", async (req, res, next) => {
  try {
    if (!mongoose.isValidObjectId(req.params.id)) return res.status(404).json({ error: "Dataset not found." });
    const dataset = await Dataset.findOne({ _id: req.params.id, owner: req.user.id }).select("_id");
    if (!dataset) return res.status(404).json({ error: "Dataset not found." });
    const runs = await FraudRun.find({ dataset: dataset.id, owner: req.user.id }).sort({ createdAt: -1 }).limit(20);
    return res.json({ runs: runs.map((run) => ({
      id: run.id,
      modelName: run.modelName,
      modelVersion: run.modelVersion,
      featureColumns: run.featureColumns,
      rowsScored: run.rowsScored,
      flaggedCount: run.flaggedCount,
      flaggedRate: run.flaggedRate,
      topCandidates: run.topCandidates,
      caveat: run.caveat,
      createdAt: run.createdAt,
    })) });
  } catch (error) { return next(error); }
});

router.post("/:id/forecasts", async (req, res, next) => {
  try {
    if (!mongoose.isValidObjectId(req.params.id)) return res.status(404).json({ error: "Dataset not found." });
    const dataset = await Dataset.findOne({ _id: req.params.id, owner: req.user.id });
    if (!dataset) return res.status(404).json({ error: "Dataset not found." });
    const { timeColumn, targetColumn } = req.body;
    const horizon = Number(req.body.horizon);
    if (typeof timeColumn !== "string" || typeof targetColumn !== "string") {
      return res.status(400).json({ error: "Choose a time column and a numeric value column." });
    }
    const csv = await fs.readFile(path.join(uploadDir, dataset.storageName), "utf8");
    let result;
    try { result = forecastSeries(parseCsv(csv), timeColumn, targetColumn, horizon); }
    catch (error) { return res.status(400).json({ error: error.message }); }
    const run = await ForecastRun.create({ owner: req.user.id, dataset: dataset.id, ...result });
    return res.status(201).json({ run: { ...result, id: run.id, createdAt: run.createdAt } });
  } catch (error) { return next(error); }
});

router.get("/:id/forecasts", async (req, res, next) => {
  try {
    if (!mongoose.isValidObjectId(req.params.id)) return res.status(404).json({ error: "Dataset not found." });
    const dataset = await Dataset.findOne({ _id: req.params.id, owner: req.user.id }).select("_id");
    if (!dataset) return res.status(404).json({ error: "Dataset not found." });
    const runs = await ForecastRun.find({ dataset: dataset.id, owner: req.user.id }).sort({ createdAt: -1 }).limit(20);
    return res.json({ runs: runs.map((run) => ({
      id: run.id,
      method: run.method,
      observationsUsed: run.observationsUsed,
      timeColumn: run.timeColumn,
      targetColumn: run.targetColumn,
      horizon: run.horizon,
      holdout: run.holdout,
      predictions: run.predictions,
      caveat: run.caveat,
      createdAt: run.createdAt,
    })) });
  } catch (error) { return next(error); }
});

router.get("/dashboard/summary", async (req, res, next) => {
  try {
    const [datasets, totalDatasets, [totals]] = await Promise.all([
      Dataset.find({ owner: req.user.id }).sort({ createdAt: -1 }).limit(100),
      Dataset.countDocuments({ owner: req.user.id }),
      Dataset.aggregate([
        { $match: { owner: req.user._id } },
        { $group: {
          _id: null,
          averageCompleteness: { $avg: "$quality.completeness" },
          issueCount: { $sum: "$quality.issueCount" },
          totalRows: { $sum: "$rowCount" },
        } },
      ]),
    ]);
    res.json({
      totalDatasets,
      qualityScore: Number((totals?.averageCompleteness || 0).toFixed(1)),
      totalRows: totals?.totalRows || 0,
      issueCount: totals?.issueCount || 0,
      datasets: datasets.slice(0, 8).map(serialize),
      recentActivities: datasets.slice(0, 5).map((item) => ({
        id: item.id,
        type: "upload",
        message: `Dataset “${item.name}” uploaded.`,
        timestamp: item.createdAt,
      })),
    });
  } catch (error) { next(error); }
});

module.exports = router;
module.exports.runAnomalyScan = runAnomalyScan;
