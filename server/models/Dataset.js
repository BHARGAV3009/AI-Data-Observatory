const mongoose = require("mongoose");

const datasetSchema = new mongoose.Schema(
  {
    owner: { type: mongoose.Schema.Types.ObjectId, ref: "User", required: true, index: true },
    name: { type: String, required: true, trim: true, maxlength: 255 },
    storageName: { type: String, required: true, unique: true },
    rowCount: { type: Number, required: true },
    columnCount: { type: Number, required: true },
    columns: { type: [mongoose.Schema.Types.Mixed], default: [] },
    preview: { type: [mongoose.Schema.Types.Mixed], default: [] },
    quality: { type: mongoose.Schema.Types.Mixed, required: true },
    byteSize: { type: Number, required: true },
  },
  { timestamps: true }
);

module.exports = mongoose.model("Dataset", datasetSchema);
