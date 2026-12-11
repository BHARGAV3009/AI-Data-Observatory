const express = require("express");
const { requireAuth } = require("../middleware/requireAuth");

const router = express.Router();
router.use(requireAuth);

router.get("/fraud/status", async (_req, res) => {
  const baseUrl = process.env.FRAUD_SERVICE_URL || "http://127.0.0.1:8001";
  try {
    const response = await fetch(`${baseUrl}/health`, { signal: AbortSignal.timeout(5000) });
    const result = await response.json().catch(() => ({}));
    if (!response.ok) return res.status(503).json({ available: false, error: "Fraud model service is unavailable." });
    return res.json({ available: true, ...result });
  } catch {
    return res.status(503).json({ available: false, error: "Fraud model service is unavailable. Train the model and start AIDO-ML." });
  }
});

module.exports = router;
