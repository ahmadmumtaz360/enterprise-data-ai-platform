select * from {{ ref('country_revenue') }} where revenue_cents < 0
