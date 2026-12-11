const mongoose = require("mongoose");

const forecastRunSchema = new mongoose.Schema(
  {
    owner: { type: mongoose.Schema.Types.ObjectId, ref: "User", required: true, index: true },
    dataset: { type: mongoose.Schema.Types.ObjectId, ref: "Dataset", required: true, index: true },
    method: { type: String, required: true },
    observationsUsed: { type: Number, required: true },
    timeColumn: { type: String, required: true },
    targetColumn: { type: String, required: true },
    horizon: { type: Number, required: true },
    holdout: { type: mongoose.Schema.Types.Mixed, required: true },
    predictions: { type: [mongoose.Schema.Types.Mixed], default: [] },
    caveat: { type: String, required: true },
  },
  { timestamps: true }
);

module.exports = mongoose.model("ForecastRun", forecastRunSchema);
