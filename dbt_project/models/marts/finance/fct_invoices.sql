-- Gold layer fact invoices model for finance domain
-- Sources: stg_finance__invoices

{{ config(
    tags=['finance'],
    meta={'domain': 'finance'}
) }}

with invoices as (
    select *
    from {{ ref('stg_finance__invoices') }}
),

dim_campaigns as (
    select *
    from {{ ref('stg_finance__campaigns') }}
),

fact_invoices as (
    select
        i.invoice_id,
        i.customer_id,
        i.invoice_date,
        i.amount_usd,
        i.status,
        'finance' as domain
    from invoices i
)

select * from fact_invoices