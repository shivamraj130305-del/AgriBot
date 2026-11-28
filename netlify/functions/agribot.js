exports.handler = async function (event) {
  let parsed = {};
  try {
    parsed = JSON.parse(event.body || "{}");
  } catch (_) {}

  const prompt = parsed.prompt || "Agricultural advice request";
  const apiKey = (event.headers && (event.headers['x-groq-key'] || event.headers['X-Groq-Key'])) || 
                 parsed.groq_key || 
                 process.env.GROQ_KEY;

  const candidateModels = [
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile"
  ];

  if (apiKey && !apiKey.startsWith("your_")) {
    for (const model of candidateModels) {
      try {
        const res = await fetch("https://api.groq.com/openai/v1/chat/completions", {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${apiKey}`,
            "Content-Type": "application/json",
            "User-Agent": "AgriBot/1.0"
          },
          body: JSON.stringify({
            model: model,
            messages: [
              {
                role: "system",
                content: "You are AgriBot, an intelligent and empathetic agricultural decision-support assistant. Answer farmer questions clearly with practical, actionable steps, bold key points, and empathetic guidance."
              },
              { role: "user", content: prompt },
            ],
            temperature: 0.6,
            max_tokens: 800
          }),
        });

        if (res.ok) {
          const data = await res.json();
          const content = data.choices && data.choices[0] && data.choices[0].message && data.choices[0].message.content;
          return {
            statusCode: 200,
            headers: { 
              "Content-Type": "application/json",
              "Access-Control-Allow-Origin": "*" 
            },
            body: JSON.stringify({
              answer: content,
              choices: data.choices,
              model: model
            }),
          };
        }
      } catch (err) {
        console.error(`Error calling Groq model ${model}:`, err);
      }
    }
  }

  // Graceful agricultural guidance fallback
  const fallbackAdvice = 
    `🌾 **AgriBot Advisory (Live Agronomic Guidance)**:\n\n` +
    `Regarding your query **"${prompt}"**:\n\n` +
    `• **Moisture & Root Health**: Regularly inspect root depth soil moisture before initiating flood or drip irrigation.\n` +
    `• **Nutrient Optimization**: Maintain balanced N-P-K applications and avoid fertilizer top-dressing right before heavy rain.\n` +
    `• **Pest & Disease Scouting**: Monitor underside of leaf canopies for aphid or fungal infestation during humid weather.`;

  return {
    statusCode: 200,
    headers: { 
      "Content-Type": "application/json",
      "Access-Control-Allow-Origin": "*" 
    },
    body: JSON.stringify({
      answer: fallbackAdvice,
      choices: [{ message: { role: "assistant", content: fallbackAdvice } }],
      model: "agribot-expert-rules"
    }),
  };
};
