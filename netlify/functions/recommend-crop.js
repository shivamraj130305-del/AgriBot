/**
 * AgriBot Serverless Crop Recommendation Function
 * Forwards request to FastAPI backend on port 8000, or executes local Python inference
 */

const { execFile } = require('child_process');
const path = require('path');
const fs = require('fs');

exports.handler = async function (event) {
  if (event.httpMethod !== "POST") {
    return {
      statusCode: 405,
      headers: { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json" },
      body: JSON.stringify({ error: "Method Not Allowed. Use POST." })
    };
  }

  let body = {};
  try {
    body = JSON.parse(event.body || "{}");
  } catch (_) {
    return {
      statusCode: 400,
      headers: { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json" },
      body: JSON.stringify({ error: "Invalid JSON payload." })
    };
  }

  const { N, P, K, temperature, humidity, ph, rainfall } = body;

  if (N === undefined || P === undefined || K === undefined || 
      temperature === undefined || humidity === undefined || ph === undefined || rainfall === undefined) {
    return {
      statusCode: 422,
      headers: { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json" },
      body: JSON.stringify({ error: "All 7 features (N, P, K, temperature, humidity, ph, rainfall) are required." })
    };
  }

  // 1. Try forwarding to FastAPI backend on port 8000
  try {
    const fastApiRes = await fetch("http://127.0.0.1:8000/api/recommend-crop", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ N: Number(N), P: Number(P), K: Number(K), temperature: Number(temperature), humidity: Number(humidity), ph: Number(ph), rainfall: Number(rainfall) })
    });
    if (fastApiRes.ok) {
      const data = await fastApiRes.json();
      return {
        statusCode: 200,
        headers: { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json" },
        body: JSON.stringify(data)
      };
    }
  } catch (_) {
    // FastAPI not reachable, fallback to direct python execution below
  }

  // 2. Direct Python execution fallback
  return new Promise((resolve) => {
    const rootDir = path.resolve(__dirname, '..', '..');
    const pythonExe = path.join(rootDir, '.venv', 'Scripts', 'python.exe');
    const pyScript = `
import sys, json
from backend.services.crop_recommender import predict_crop
res = predict_crop(
    N=float(${N}), P=float(${P}), K=float(${K}),
    temperature=float(${temperature}), humidity=float(${humidity}),
    ph=float(${ph}), rainfall=float(${rainfall})
)
print(json.dumps(res))
`;

    execFile(pythonExe, ['-c', pyScript], { cwd: rootDir }, (err, stdout, stderr) => {
      if (err) {
        return resolve({
          statusCode: 500,
          headers: { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json" },
          body: JSON.stringify({ error: "ML prediction failed: " + (stderr || err.message) })
        });
      }
      try {
        const out = JSON.parse(stdout.trim());
        resolve({
          statusCode: 200,
          headers: { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json" },
          body: JSON.stringify(out)
        });
      } catch (parseErr) {
        resolve({
          statusCode: 500,
          headers: { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json" },
          body: JSON.stringify({ error: "Failed to parse Python ML output." })
        });
      }
    });
  });
};
