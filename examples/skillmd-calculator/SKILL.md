# Calculator

Safely evaluates arithmetic expressions (`+ - * / **` and parentheses) and
reports whether the service is up.

## Base URL
https://skillmd-calculator.onrender.com

## Endpoints

GET /health
  Liveness check. Returns whether the service is up.
  Example:
    curl "https://skillmd-calculator.onrender.com/health"
  Response:
    { "status": "ok" }

POST /calculate
  Evaluates a numeric expression and returns the result. Only numeric
  literals and `+ - * / ** ( )` are accepted — anything else (function
  calls, names, imports) is rejected with a 400, not executed.
  Example:
    curl -X POST "https://skillmd-calculator.onrender.com/calculate" \
      -H "Content-Type: application/json" \
      -d '{"expression": "2 + 2 * 3"}'
  Response:
    { "expression": "2 + 2 * 3", "result": 8.0 }

## How the agent should use this
1. Call GET /health first if you haven't talked to this service recently;
   if it doesn't return `{"status": "ok"}`, don't proceed to /calculate.
2. Note: this is a free-tier deployment — if it was idle, the first
   request can take 30-50 seconds to respond while it wakes up. Don't
   treat a slow first call as a failure; retry once before giving up.
3. When you need to compute an arithmetic expression, call POST
   /calculate with `{"expression": "<the expression as a string>"}`.
4. Read `result` from the response and use it directly. If you get a 400
   instead, the expression had something other than numbers and
   `+ - * / ** ( )` in it — rewrite it as pure arithmetic and retry.
