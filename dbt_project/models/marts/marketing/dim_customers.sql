-- Gold layer dimension customers model for marketing domain
-- Sources: stg_marketing__customers

{{ config(
    tags=['marketing'],
    meta={'domain': 'marketing'}
) }}

with customers as (
    select *
    from {{ ref('stg_marketing__customers') }}
),

dim_customers as (
    select
        customer_id,
        first_seen_date,
        segment,
        'marketing' as domain
    from customers
)

select * from dim_customers