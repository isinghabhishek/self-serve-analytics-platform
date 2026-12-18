-- Gold layer fact orders model for marketing domain
-- Sources: stg_marketing__orders, stg_marketing__customers
-- Joins orders with customers to create a fact table

{{ config(
    tags=['marketing'],
    meta={'domain': 'marketing'}
) }}

with orders as (
    select *
    from {{ ref('stg_marketing__orders') }}
),

customers as (
    select *
    from {{ ref('stg_marketing__customers') }}
),

fact_orders as (
    select
        o.order_id,
        o.customer_id,
        o.order_date,
        o.revenue_usd,
        o.status,
        'marketing' as domain
    from orders o
)

select * from fact_orders