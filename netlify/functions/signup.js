let bcrypt = null;
try {
  bcrypt = require('bcryptjs');
} catch (_) {}

exports.handler = async function (event) {
  if (event.httpMethod !== "POST") {
    return { statusCode: 405, body: "Method Not Allowed" };
  }

  try {
    const { name, email, password, phone, state, date_of_birth } = JSON.parse(event.body || "{}");

    if (!email || !password || !name) {
      return {
        statusCode: 400,
        headers: { "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({ error: "Name, email, and password are required." }),
      };
    }

    if (password.length < 8) {
      return {
        statusCode: 400,
        headers: { "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({ error: "Password must be at least 8 characters long." }),
      };
    }

    const SUPABASE_URL = process.env.SUPABASE_URL;
    const SUPABASE_KEY = process.env.SUPABASE_KEY;

    // If Supabase credentials are not set, return simulated success for local dev
    if (!SUPABASE_URL || SUPABASE_URL.includes("your-project")) {
      return {
        statusCode: 200,
        headers: { "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({
          success: true,
          message: "Account created successfully (Local Dev Mode)!",
          user: { name, email, state }
        }),
      };
    }

    // Securely hash password with bcrypt if available
    let hashedPassword = password;
    if (bcrypt) {
      hashedPassword = await bcrypt.hash(password, 10);
    }

    // Check if user already exists
    const checkRes = await fetch(
      `${SUPABASE_URL}/rest/v1/users?email=eq.${encodeURIComponent(email)}&select=email`,
      {
        headers: {
          apikey: SUPABASE_KEY,
          Authorization: `Bearer ${SUPABASE_KEY}`,
        },
      }
    );

    const existingUsers = await checkRes.json();
    if (Array.isArray(existingUsers) && existingUsers.length > 0) {
      return {
        statusCode: 409,
        headers: { "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({ error: "An account with this email already exists." }),
      };
    }

    // Insert user into Supabase
    const insertRes = await fetch(`${SUPABASE_URL}/rest/v1/users`, {
      method: "POST",
      headers: {
        apikey: SUPABASE_KEY,
        Authorization: `Bearer ${SUPABASE_KEY}`,
        "Content-Type": "application/json",
        Prefer: "return=representation",
      },
      body: JSON.stringify({
        name,
        email,
        password: hashedPassword,
        phone,
        state,
        date_of_birth,
      }),
    });

    if (!insertRes.ok) {
      const errData = await insertRes.text();
      return {
        statusCode: 500,
        headers: { "Access-Control-Allow-Origin": "*" },
        body: JSON.stringify({ error: "Database error: " + errData }),
      };
    }

    const createdUsers = await insertRes.json();
    const newUser = createdUsers[0];
    const { password: _, ...safeUser } = newUser;

    return {
      statusCode: 200,
      headers: { "Access-Control-Allow-Origin": "*" },
      body: JSON.stringify({
        success: true,
        message: "Account created successfully!",
        user: safeUser,
      }),
    };
  } catch (err) {
    return {
      statusCode: 500,
      headers: { "Access-Control-Allow-Origin": "*" },
      body: JSON.stringify({ error: "Signup failed: " + err.message }),
    };
  }
};
