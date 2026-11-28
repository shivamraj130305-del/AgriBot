exports.handler = async function (event) {
  if (event.httpMethod !== "POST") {
    return { statusCode: 405, body: "Method Not Allowed" };
  }

  try {
    let payload = {};
    if (event.headers["content-type"]?.includes("application/json")) {
      payload = JSON.parse(event.body || "{}");
    } else {
      // URL-encoded form data fallback
      const params = new URLSearchParams(event.body || "");
      payload = {
        name: params.get("name"),
        email: params.get("email"),
        phone: params.get("phone"),
        message: params.get("message")
      };
    }

    const { name, email, phone, message } = payload;
    if (!name || !email || !message) {
      return {
        statusCode: 400,
        headers: { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json" },
        body: JSON.stringify({ error: "Name, email, and message are required." }),
      };
    }

    const SUPABASE_URL = process.env.SUPABASE_URL;
    const SUPABASE_KEY = process.env.SUPABASE_KEY;

    if (SUPABASE_URL && !SUPABASE_URL.includes("your-project")) {
      try {
        await fetch(`${SUPABASE_URL}/rest/v1/contact_messages`, {
          method: "POST",
          headers: {
            apikey: SUPABASE_KEY,
            Authorization: `Bearer ${SUPABASE_KEY}`,
            "Content-Type": "application/json"
          },
          body: JSON.stringify({ name, email, phone, message, submitted_at: new Date().toISOString() })
        });
      } catch (e) {
        console.error("Supabase contact write error:", e);
      }
    }

    return {
      statusCode: 200,
      headers: { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json" },
      body: JSON.stringify({ success: true, message: "Thank you! Your message has been received." }),
    };
  } catch (err) {
    return {
      statusCode: 500,
      headers: { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json" },
      body: JSON.stringify({ error: "Error submitting message: " + err.message }),
    };
  }
};
