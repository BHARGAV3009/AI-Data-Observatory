require("dotenv").config({ path: [".env.local", ".env"] });
const mongoose = require("mongoose");
const app = require("./app");

const port = Number(process.env.PORT || 5000);

async function start() {
  if (!process.env.MONGO_URI || !process.env.JWT_SECRET || process.env.JWT_SECRET.length < 32) {
    throw new Error("Set MONGO_URI and a JWT_SECRET of at least 32 characters in server/.env.");
  }
  await mongoose.connect(process.env.MONGO_URI);
  app.listen(port, () => console.log(`AIDO API listening on port ${port}`));
}

if (require.main === module) {
  start().catch((error) => {
    console.error(`Could not start AIDO API: ${error.message}`);
    process.exitCode = 1;
  });
}

module.exports = { start };
