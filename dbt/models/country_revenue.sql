select country, count(*) as orders, sum(amount_cents) as revenue_cents
from {{ source('platform', 'silver_orders') }}
group by country
