SELECT
    customer_id,
    INITCAP(TRIM(first_name)) AS first_name,
    INITCAP(TRIM(last_name)) AS last_name,
    LOWER(TRIM(email)) AS email,
    TRIM(phone) AS phone,
    signup_date,
    is_active,
    created_at,
    updated_at
FROM {{ source('retail', 'customers') }}
