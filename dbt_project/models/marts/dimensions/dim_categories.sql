SELECT
    MD5(CAST(category_id AS TEXT)) AS category_key,   -- surrogate key
    category_id,
    category_name,
    description,
    created_at,
    updated_at
FROM {{ ref('stg_categories') }}
