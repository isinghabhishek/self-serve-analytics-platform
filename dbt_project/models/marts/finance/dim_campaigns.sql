-- Gold layer dimension campaigns model for finance domain
-- Sources: stg_finance__campaigns

{{ config(
    tags=['finance'],
    meta={'domain': 'finance'}
) }}

with campaigns as (
    select *
    from {{ ref('stg_finance__campaigns') }}
),

dim_campaigns as (
    select
        campaign_id,
        name,
        channel,
        start_date,
        'finance' as domain
    from campaigns
)

select * from dim_campaigns