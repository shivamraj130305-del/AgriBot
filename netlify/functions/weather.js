exports.handler = async function (event) {
  const city = event.queryStringParameters.city;

  try {
    const res = await fetch(
      `https://api.openweathermap.org/data/2.5/weather?q=${city},IN&appid=${process.env.OWM_KEY}&units=metric`
    );
    const data = await res.json();
    return {
      statusCode: 200,
      headers: { "Access-Control-Allow-Origin": "*" },
      body: JSON.stringify(data),
    };
  } catch (err) {
    return {
      statusCode: 500,
      body: JSON.stringify({ error: "Failed to fetch weather" }),
    };
  }
};