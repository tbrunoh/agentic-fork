CREATE OR REPLACE TABLE agentic_fork.own_evidence AS
WITH c AS (
  SELECT * FROM UNNEST([
    STRUCT('ng' AS cc, '234' AS dial, r'\bNGN\b|₦' AS cur, r'Nigeria' AS nm),
    ('ke', '254', r'\bKES\b|KSh', r'Kenya'),
    ('za', '27', r'\bZAR\b', r'South Africa'),
    ('gh', '233', r'\bGHS\b|GH₵|GH¢', r'Ghana'),
    ('eg', '20', r'\bEGP\b|ج\.م', r'Egypt|مصر'),
    ('in', '91', r'\bINR\b|₹', r'India'),
    ('br', '55', r'\bBRL\b|R\$', r'Brazil|Brasil'),
    ('us', '1', r'\bUSD\b', r'United States|USA'),
    ('ao', '244', r'\bAOA\b', r'Angola'),
    ('bw', '267', r'\bBWP\b', r'Botswana'),
    ('ci', '225', r'\bXOF\b|FCFA', r"Côte d'Ivoire|Cote d'Ivoire|Ivory Coast"),
    ('et', '251', r'\bETB\b', r'Ethiopia'),
    ('ma', '212', r'\bMAD\b', r'Morocco|Maroc'),
    ('mz', '258', r'\bMZN\b', r'Mozambique|Moçambique'),
    ('na', '264', r'\bNAD\b|N\$', r'Namibia'),
    ('rw', '250', r'\bRWF\b|FRw', r'Rwanda'),
    ('sn', '221', r'\bXOF\b|FCFA', r'Senegal|Sénégal'),
    ('tg', '228', r'\bXOF\b|FCFA', r'Togo'),
    ('tz', '255', r'\bTZS\b|TSh', r'Tanzania'),
    ('ug', '256', r'\bUGX\b|USh', r'Uganda'),
    ('zw', '263', r'\bZWL\b|\bZiG\b', r'Zimbabwe')]))
SELECT l.cc, l.origin,
  REGEXP_CONTAINS(NET.HOST(l.origin), CONCAT(r'\.', l.cc, '$')) AS cctld,
  REGEXP_CONTAINS(h.response_body, CONCAT(r'(\+|%2B)', c.dial, r'[\s.\-()]*\d([\s.\-()]*\d){6,}')) AS phone,
  REGEXP_CONTAINS(h.response_body, CONCAT(r'(?i)"addressCountry"\s*:\s*("(', UPPER(l.cc), '|', c.nm, r')"|\{[^}]*"name"\s*:\s*"(', UPPER(l.cc), '|', c.nm, ')")')) AS addr,
  REGEXP_CONTAINS(h.response_body, c.cur) AS cur,
  h.page IS NOT NULL AS has_html
FROM agentic_fork.labels_input l JOIN c USING (cc)
LEFT JOIN agentic_fork.html_202611_mobile h ON h.page = l.page

;
-- The HTML table holds one row per country and page, so collapse to one row per country and origin.
CREATE OR REPLACE TABLE agentic_fork.own_evidence2 AS
SELECT cc, origin, LOGICAL_OR(cctld) AS cctld, LOGICAL_OR(IFNULL(phone, FALSE)) AS phone, LOGICAL_OR(IFNULL(addr, FALSE)) AS addr,
       LOGICAL_OR(IFNULL(cur, FALSE)) AS cur, LOGICAL_OR(has_html) AS has_html, COUNT(*) AS n_docs
FROM agentic_fork.own_evidence GROUP BY cc, origin;
