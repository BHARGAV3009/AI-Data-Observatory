const express = require("express");
const cors = require("cors");
const authRoutes = require("./routes/auth");
const datasetRoutes = require("./routes/datasets");
const mlRoutes = require("./routes/ml");

const app = express();
const allowedOrigin = process.env.CLIENT_ORIGIN || "http://localhost:5173";

app.disable("x-powered-by");
app.use(cors({ origin: allowedOrigin, credentials: true }));
app.use((req, res, next) => {
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("Referrer-Policy", "same-origin");
  next();
});
app.use(express.json({ limit: "32kb" }));

app.get("/api/health", (_req, res) => {
  const database = require("mongoose").connection.readyState === 1 ? "connected" : "disconnected";
  return res.status(database === "connected" ? 200 : 503).json({ status: database === "connected" ? "ok" : "degraded", database });
});
app.use("/api/auth", authRoutes);
app.use("/api/datasets", datasetRoutes);
app.use("/api/ml", mlRoutes);
app.use((req, res) => res.status(404).json({ error: "Route not found." }));
app.use((error, _req, res, _next) => {
  if (error.type === "entity.too.large") return res.status(413).json({ error: "Request exceeds the 10 MB limit." });
  if (process.env.NODE_ENV !== "production") console.error(error);
  return res.status(500).json({ error: "An unexpected server error occurred." });
});

module.exports = app;
