SELECT
    MD5(CAST(a.address_id AS TEXT)) AS address_key,   -- surrogate key
    a.address_id,
    a.customer_id,
    a.address_type,
    a.address_line,
    a.city,
    a.state,
    r.region,                                         -- from the seed
    a.country,
    a.postal_code,
    a.is_default,
    a.created_at,
    a.updated_at
FROM {{ ref('stg_addresses') }} a
LEFT JOIN {{ ref('state_region') }} r
    ON a.state = r.state
