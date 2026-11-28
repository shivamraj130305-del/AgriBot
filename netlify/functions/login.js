let bcrypt = null;
try {
  bcrypt = require('bcryptjs');
} catch (_) {}

exports.handler = async function (event) {
  if (event.httpMethod !== "POST") {
    return { statusCode: 405, body: "Method Not Allowed" };
  }

  try {
    const { email, password } = JSON.parse(event.body || "{}");

    if (!email || !password) {
      return {
        statusCode: 400,
        headers: { "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({ error: "Email and password are required." }),
      };
    }

    const SUPABASE_URL = process.env.SUPABASE_URL;
    const SUPABASE_KEY = process.env.SUPABASE_KEY;

    // Local dev mock authentication when Supabase is not configured
    if (!SUPABASE_URL || SUPABASE_URL.includes("your-project")) {
      return {
        statusCode: 200,
        headers: { "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({
          success: true,
          user: {
            name: email.split("@")[0].replace(/[._]/g, " ").replace(/\b\w/g, l => l.toUpperCase()),
            email: email,
            state: "Delhi"
          }
        }),
      };
    }

    // Query user by email
    const res = await fetch(
      `${SUPABASE_URL}/rest/v1/users?email=eq.${encodeURIComponent(email)}&select=name,email,state,password`,
      {
        headers: {
          apikey: SUPABASE_KEY,
          Authorization: `Bearer ${SUPABASE_KEY}`,
        },
      }
    );

    const users = await res.json();

    if (!Array.isArray(users) || users.length === 0) {
      return {
        statusCode: 401,
        headers: { "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({ error: "Invalid email or password." }),
      };
    }

    const user = users[0];
    let passwordMatches = false;

    // Check bcrypt hash or fallback to legacy comparison
    if (bcrypt && user.password && (user.password.startsWith("$2a$") || user.password.startsWith("$2b$") || user.password.startsWith("$2y$"))) {
      passwordMatches = await bcrypt.compare(password, user.password);
    } else {
      passwordMatches = (password === user.password);
    }

    if (!passwordMatches) {
      return {
        statusCode: 401,
        headers: { "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({ error: "Invalid email or password." }),
      };
    }

    const { password: _, ...safeUser } = user;
    return {
      statusCode: 200,
      headers: { "Access-Control-Allow-Origin": "*" },
      body: JSON.stringify({ success: true, user: safeUser }),
    };
  } catch (err) {
    return {
      statusCode: 500,
      headers: { "Access-Control-Allow-Origin": "*" },
      body: JSON.stringify({ error: "Login failed: " + err.message }),
    };
  }
};
