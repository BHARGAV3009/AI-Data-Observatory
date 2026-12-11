const mongoose = require("mongoose");

const anomalyRunSchema = new mongoose.Schema(
  {
    owner: { type: mongoose.Schema.Types.ObjectId, ref: "User", required: true, index: true },
    dataset: { type: mongoose.Schema.Types.ObjectId, ref: "Dataset", required: true, index: true },
    model: { type: String, required: true },
    columns: { type: [String], required: true },
    rowsScanned: { type: Number, required: true },
    anomalyCount: { type: Number, required: true },
    anomalyRate: { type: Number, required: true },
    decisionThreshold: { type: Number, required: true },
    sampleAnomalies: { type: [mongoose.Schema.Types.Mixed], default: [] },
    caveat: { type: String, required: true },
  },
  { timestamps: true }
);

module.exports = mongoose.model("AnomalyRun", anomalyRunSchema);
