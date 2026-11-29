CREATE OR REPLACE TABLE agentic_fork.labels_input AS
WITH h AS (
  SELECT page, ANY_VALUE(response_body) AS body
  FROM agentic_fork.html_202611_mobile GROUP BY page
),
txt AS (
  SELECT page,
    SUBSTR(TRIM(REGEXP_REPLACE(REGEXP_EXTRACT(body, r'(?is)<title[^>]*>(.*?)</title>'), r'\s+', ' ')), 1, 300) AS title,
    SUBSTR(TRIM(REGEXP_REPLACE(COALESCE(
      REGEXP_EXTRACT(body, r'(?is)<meta[^>]+name=["\']description["\'][^>]*content=["\']([^"\']*)'),
      REGEXP_EXTRACT(body, r'(?is)<meta[^>]+content=["\']([^"\']*)["\'][^>]*name=["\']description["\']')), r'\s+', ' ')), 1, 300) AS description,
    ARRAY(SELECT SUBSTR(TRIM(REGEXP_REPLACE(REGEXP_REPLACE(x, r'<[^>]+>', ' '), r'\s+', ' ')), 1, 300)
          FROM UNNEST(REGEXP_EXTRACT_ALL(body, r'(?is)<h[1-3][^>]*>(.*?)</h[1-3]>')) x WITH OFFSET o
          WHERE TRIM(REGEXP_REPLACE(REGEXP_REPLACE(x, r'<[^>]+>', ' '), r'\s+', ' ')) != ''
          ORDER BY o LIMIT 20) AS headings
  FROM h
),
p AS (
  SELECT page, ANY_VALUE(technologies) AS technologies, ANY_VALUE(structured_data) AS structured_data
  FROM agentic_fork.pages_202611_mobile GROUP BY page
)
SELECT
  TO_HEX(MD5(CONCAT(m.cc, '|', m.origin))) AS id,
  m.cc, m.origin, m.page, m.ring, m.country_rank,
  t.title, t.description, t.headings,
  ARRAY(SELECT DISTINCT ty FROM UNNEST(ARRAY_CONCAT(
      REGEXP_EXTRACT_ALL(TO_JSON_STRING(p.structured_data.structured_data.rendered.jsonld_scripts), r'@type\\?"\s*:\s*\[?\s*\\?"([A-Za-z]+)'),
      REGEXP_EXTRACT_ALL(TO_JSON_STRING(p.structured_data.structured_data.rendered.microdata_itemtypes), r'schema\.org/([A-Za-z]+)'))) ty
    ORDER BY ty LIMIT 40) AS schema_types,
  ARRAY(SELECT DISTINCT tt.technology FROM UNNEST(p.technologies) tt
        WHERE NOT EXISTS (SELECT 1 FROM UNNEST(tt.categories) c
                          WHERE c IN ('Live chat','Payment processors','Ecommerce'))
          AND NOT REGEXP_CONTAINS(LOWER(tt.technology), r'\b(stripe|adyen|paypal|braintree|checkout\.com|paystack|flutterwave|interswitch|payfast|ozow|yoco|peach payments|paymob|fawry|hubtel|pesapal|dpo|m-pesa|mpesa|mtn momo|wave|orange money|instamojo|razorpay|payu|cashfree|mercado pago|pagseguro|pagbank|pagar\.me|cielo|stone|ccavenue|billdesk|paytm|phonepe|square|authorize\.net|cinetpay|paydunya|cmi|chapa|telebirr|remita|monnify|opay|cellulant|tingg|ipay africa|pix|upi|shop pay|google pay|apple pay|whatsapp business chat|akamai bot manager|datadome|perimeterx|kasada|cloudflare bot management|imperva|recaptcha|cloudflare turnstile|hcaptcha)\b')
        ORDER BY tt.technology LIMIT 60) AS technologies
FROM agentic_fork.pages_202611_mobile m
LEFT JOIN txt t USING (page)
LEFT JOIN p USING (page)
