/**
 * AgriBot Unified Local Development Server
 * 
 * Features:
 * - Serves static front-end assets with correct MIME types
 * - Natively executes Netlify functions located in netlify/functions/
 * - Proxies /api/* requests to Python FastAPI (port 8000) or maps to Netlify functions
 * - Transparent Groq LLaMA 3.3 calling with dynamic fallback reasoning
 */

const http = require('http');
const fs = require('fs');
const path = require('path');
const url = require('url');

function loadEnv() {
  const envPath = path.join(__dirname, '.env');
  if (fs.existsSync(envPath)) {
    const lines = fs.readFileSync(envPath, 'utf8').split('\n');
    for (const line of lines) {
      const trimmed = line.trim();
      if (!trimmed || trimmed.startsWith('#')) continue;
      const idx = trimmed.indexOf('=');
      if (idx !== -1) {
        const key = trimmed.slice(0, idx).trim();
        const value = trimmed.slice(idx + 1).trim();
        if (!process.env[key]) {
          process.env[key] = value.replace(/^["']|["']$/g, '');
        }
      }
    }
    console.log('🌾 [ENV] Loaded configuration from .env');
  }
}

loadEnv();

const PORT = parseInt(process.env.PORT || '3000', 10);
const FASTAPI_PORT = parseInt(process.env.FASTAPI_PORT || '8000', 10);
const PUBLIC_DIR = __dirname;
const FUNCTIONS_DIR = path.join(__dirname, 'netlify', 'functions');

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.gif': 'image/gif',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
  '.webp': 'image/webp',
};

async function proxyToFastAPI(req, res, pathname, query, body) {
  const queryString = url.format({ query }).replace(/^\?/, '');
  const targetPath = pathname + (queryString ? `?${queryString}` : '');
  
  const options = {
    hostname: '127.0.0.1',
    port: FASTAPI_PORT,
    path: targetPath,
    method: req.method,
    headers: {
      ...req.headers,
      host: `127.0.0.1:${FASTAPI_PORT}`
    }
  };

  return new Promise((resolve) => {
    const proxyReq = http.request(options, (proxyRes) => {
      res.writeHead(proxyRes.statusCode, proxyRes.headers);
      proxyRes.pipe(res);
      resolve(true);
    });

    proxyReq.on('error', () => {
      resolve(false);
    });

    if (body) {
      proxyReq.write(body);
    }
    proxyReq.end();
  });
}

// Intelligent expert agricultural advice generator when offline
function generateExpertAgriAdvice(prompt, context = {}) {
  const p = (prompt || "").toLowerCase();
  const crop = context.crop || "Rice";
  const loc = context.location || "your farm area";

  if (p.includes("step") || p.includes("required") || p.includes("action") || p.includes("what should i do")) {
    return `🌾 **Key Recommended Field Steps for ${crop} (${loc})**:\n\n` +
      `1. **Inspect Drainage & Soil Moisture**: Verify that field drainage channels are clear of weeds to prevent stagnant waterlogging.\n` +
      `2. **Adjust Irrigation Schedule**: Hold or postpone supplemental irrigation if rainfall or high moisture is forecast in your district.\n` +
      `3. **Nutrient Management**: Withhold top-dressing Nitrogen/Urea prior to anticipated heavy rain to prevent leaching into groundwater.\n` +
      `4. **Spray Operations**: Only spray insecticides or fungicides when wind speed is under 15 km/h and no rain is expected for 6 hours.\n` +
      `5. **Regular Crop Scouting**: Inspect the underside of leaves for early symptom detection (stem borer, aphids, or leaf spot).`;
  }
  
  if (p.includes("spray") || p.includes("pesticide") || p.includes("fungicide") || p.includes("chemical")) {
    return `🛡️ **Spraying Advisory Guidelines**:\n\n` +
      `• **Wind Drift Threshold**: Never spray when wind speed exceeds 15 km/h to prevent chemical drift.\n` +
      `• **Rain-Fast Window**: Ensure a minimum 4–6 hour rain-free window after application so active chemicals absorb.\n` +
      `• **Optimal Timing**: Spray early in the morning (6:30 AM – 9:00 AM) or late afternoon to avoid foliar scorching.\n` +
      `• **Safety First**: Always wear protective gloves, face mask, and eye goggles during mixing and application.`;
  }

  if (p.includes("water") || p.includes("irrigation") || p.includes("drought") || p.includes("moisture")) {
    return `💧 **Irrigation & Water Management Advisory**:\n\n` +
      `• **Current Soil Moisture**: Monitor the top 5 cm soil moisture. Water only when the root zone starts to feel friable.\n` +
      `• **Water Conservation**: For crops like Cotton and Maize, avoid continuous flooding; furrow or drip irrigation yields higher water-use efficiency.\n` +
      `• **Rain Contingency**: If rain is predicted within 48 hours in ${loc}, postpone all automated or pump irrigation cycles.`;
  }

  if (p.includes("fertilizer") || p.includes("urea") || p.includes("dap") || p.includes("npk") || p.includes("nutrient")) {
    return `🧪 **Nutrient & Fertilizer Management Plan**:\n\n` +
      `• **Basal vs Top Dressing**: Apply Phosphorus (DAP) and Potash as a basal dose; split Nitrogen (Urea) into 2–3 vegetative stages.\n` +
      `• **Moist Soil Requirement**: Apply top-dressing Urea only when the soil has adequate moisture—never in dry cracked soil or standing deep water.\n` +
      `• **Secondary Nutrients**: If yellowing of younger leaves is noticed, consider Zinc Sulphate (0.5% foliar spray) or Gypsum for sulphur.`;
  }

  return `🌾 **AgriBot Agricultural Expert Guidance**:\n\n` +
    `Regarding your inquiry on **"${prompt}"** for **${crop}** in **${loc}**:\n\n` +
    `• **Agronomic Readiness**: Align field activities with your local soil moisture and 5-day weather forecast.\n` +
    `• **Crop Protection**: Monitor plant canopy density and maintain optimal nutrient balance (N-P-K).\n` +
    `• **Action Summary**: Check the active advisory cards on your dashboard for specific sowing, watering, and spraying feasibility scores.\n\n` +
    `*(Tip: You can connect your live Groq Cloud API key in Settings to stream directly from LLaMA 3.3)*`;
}

const server = http.createServer(async (req, res) => {
  const parsedUrl = url.parse(req.url, true);
  let pathname = parsedUrl.pathname;

  let bodyChunks = [];
  req.on('data', chunk => bodyChunks.push(chunk));
  req.on('end', async () => {
    const body = Buffer.concat(bodyChunks).toString();

    // 1. Handle /api/* (Try proxying to FastAPI backend first)
    if (pathname.startsWith('/api/')) {
      const proxied = await proxyToFastAPI(req, res, pathname, parsedUrl.query, body);
      if (proxied) return;

      let funcName = pathname.replace('/api/', '').split('/')[0];
      if (funcName === 'chat') funcName = 'agribot';
      const functionFile = path.join(FUNCTIONS_DIR, `${funcName}.js`);
      if (fs.existsSync(functionFile)) {
        pathname = `/.netlify/functions/${funcName}`;
      }
    }

    // 2. Handle Netlify Functions
    if (pathname.startsWith('/.netlify/functions/')) {
      const functionName = pathname.replace('/.netlify/functions/', '').split('/')[0];
      const functionFile = path.join(FUNCTIONS_DIR, `${functionName}.js`);

      if (!fs.existsSync(functionFile)) {
        res.writeHead(404, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ error: `Function '${functionName}' not found.` }));
        return;
      }

      // Check if client provided custom Groq key in header or request body
      let clientGroqKey = req.headers['x-groq-key'] || process.env.GROQ_KEY;
      let parsedBody = {};
      try { parsedBody = JSON.parse(body || "{}"); } catch(_) {}
      if (parsedBody.groq_key) {
        clientGroqKey = parsedBody.groq_key;
      }

      // Handle agribot function with live Groq when key exists, or intelligent expert fallback
      if (functionName === 'agribot' || functionName === 'chat') {
        const userPrompt = parsedBody.prompt || "Agricultural advisory inquiry";
        const context = parsedBody.context || {};

        const candidateModels = [
          "openai/gpt-oss-120b",
          "qwen/qwen3.8-27b",
          "openai/gpt-oss-20b",
          "llama-3.3-70b-versatile"
        ];

        if (clientGroqKey && !clientGroqKey.startsWith("your_")) {
          for (const modelName of candidateModels) {
            try {
              console.log(`⚡ [Groq AI] Calling live Groq Cloud API with model (${modelName})...`);
              const groqRes = await fetch("https://api.groq.com/openai/v1/chat/completions", {
                method: "POST",
                headers: {
                  "Authorization": `Bearer ${clientGroqKey}`,
                  "Content-Type": "application/json",
                  "User-Agent": "AgriBot/1.0"
                },
                body: JSON.stringify({
                  model: modelName,
                  messages: [
                    {
                      role: "system",
                      content: "You are AgriBot, an intelligent and empathetic agricultural decision-support assistant. Answer farmer questions clearly with practical, actionable steps, bold key points, and empathetic guidance."
                    },
                    { role: "user", content: userPrompt }
                  ],
                  temperature: 0.6,
                  max_tokens: 800
                })
              });

              if (groqRes.ok) {
                const groqData = await groqRes.json();
                const aiText = groqData.choices && groqData.choices[0] && groqData.choices[0].message && groqData.choices[0].message.content;
                res.writeHead(200, { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' });
                res.end(JSON.stringify({
                  answer: aiText,
                  model: modelName,
                  choices: groqData.choices
                }));
                return;
              } else {
                console.warn(`Groq API model ${modelName} returned status: ${groqRes.status}`);
              }
            } catch (e) {
              console.error(`Groq Cloud call failed for ${modelName}:`, e.message);
            }
          }
        }

        // Dynamic expert fallback advice
        const advice = generateExpertAgriAdvice(userPrompt, context);
        res.writeHead(200, { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' });
        res.end(JSON.stringify({
          answer: advice,
          model: "agribot-expert-rules",
          choices: [{
            message: {
              role: "assistant",
              content: advice
            }
          }]
        }));
        return;
      }

      const event = {
        httpMethod: req.method,
        path: pathname,
        headers: req.headers,
        queryStringParameters: parsedUrl.query,
        body: body,
      };

      try {
        delete require.cache[require.resolve(functionFile)];
        const fn = require(functionFile);
        const result = await fn.handler(event, {});
        res.writeHead(result.statusCode || 200, {
          'Content-Type': 'application/json',
          ...(result.headers || {}),
        });
        res.end(result.body || '');
      } catch (err) {
        console.error(`❌ Netlify function execution error [${functionName}]:`, err);
        res.writeHead(500, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ error: 'Function execution error: ' + err.message }));
      }
      return;
    }

    // 3. Handle Static Files
    if (pathname === '/') {
      pathname = '/index.html';
    }

    const safePath = path.normalize(pathname).replace(/^(\.\.[\/\\])+/, '');
    const filePath = path.join(PUBLIC_DIR, safePath);

    fs.stat(filePath, (err, stats) => {
      if (err || !stats.isFile()) {
        res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
        res.end(`<h1>404 Not Found</h1><p>File <code>${pathname}</code> not found.</p>`);
        return;
      }

      const ext = path.extname(filePath).toLowerCase();
      const contentType = MIME_TYPES[ext] || 'application/octet-stream';

      res.writeHead(200, { 'Content-Type': contentType });
      fs.createReadStream(filePath).pipe(res);
    });
  });
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`
🌾 =======================================================
   AgriBot Hybrid Precision Agriculture System Running!
   -------------------------------------------------------
   • Web UI Dashboard : http://localhost:${PORT}
   • Static Files     : ${PUBLIC_DIR}
   • Netlify Functions: /.netlify/functions/*
   • FastAPI Backend  : http://localhost:${FASTAPI_PORT}
=======================================================
  `);
});

process.on('SIGINT', () => {
  console.log('\nShutting down AgriBot server...');
  server.close(() => process.exit(0));
});
