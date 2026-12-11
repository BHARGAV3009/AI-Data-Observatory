const mongoose = require("mongoose");

const fraudRunSchema = new mongoose.Schema(
  {
    owner: { type: mongoose.Schema.Types.ObjectId, ref: "User", required: true, index: true },
    dataset: { type: mongoose.Schema.Types.ObjectId, ref: "Dataset", required: true, index: true },
    modelName: { type: String, required: true },
    modelVersion: { type: String, required: true },
    featureColumns: { type: [String], required: true },
    rowsScored: { type: Number, required: true },
    flaggedCount: { type: Number, required: true },
    flaggedRate: { type: Number, required: true },
    threshold: { type: Number, required: true },
    topCandidates: { type: [mongoose.Schema.Types.Mixed], default: [] },
    caveat: { type: String, required: true },
  },
  { timestamps: true }
);

module.exports = mongoose.model("FraudRun", fraudRunSchema);
