const jwt = require("jsonwebtoken");
const User = require("../models/User");

function readCookie(header, cookieName) {
  const entry = (header || "").split(";").map((part) => part.trim()).find((part) => part.startsWith(`${cookieName}=`));
  return entry ? decodeURIComponent(entry.slice(cookieName.length + 1)) : null;
}

async function requireAuth(req, res, next) {
  try {
    const token = readCookie(req.headers.cookie, "aido_session");
    if (!token) return res.status(401).json({ error: "Authentication required." });
    const payload = jwt.verify(token, process.env.JWT_SECRET);
    const user = await User.findById(payload.sub).select("name email");
    if (!user) return res.status(401).json({ error: "Session is no longer valid." });
    req.user = user;
    return next();
  } catch {
    return res.status(401).json({ error: "Session is invalid or expired." });
  }
}

module.exports = { requireAuth };
