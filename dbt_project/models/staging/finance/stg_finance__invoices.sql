-- Silver layer staging model for finance invoices
-- Sources: bronze.finance_db_invoices
-- Deduplicates on invoice_id using ROW_NUMBER() window function

with source as (
    select * from {{ source('bronze', 'finance_db_invoices') }}
),

-- Deduplicate on invoice_id, keeping the most recent record
deduplicated as (
    select *,
        row_number() over (
            partition by invoice_id
            order by _ingested_at desc
        ) as rn
    from source
),

filtered as (
    select * from deduplicated where rn = 1
),

-- Cast and coalesce columns
final as (
    select
        cast(invoice_id as varchar) as invoice_id,
        cast(customer_id as varchar) as customer_id,
        cast(invoice_date as date) as invoice_date,
        cast(coalesce(amount_usd, '0') as numeric(12, 2)) as amount_usd,
        cast(coalesce(status, 'unknown') as varchar) as status,
        cast(_ingestion_date as date) as _ingestion_date,
        cast(_source_name as varchar) as _source_name,
        cast(_ingested_at as timestamp) as _ingested_at
    from filtered
)

select * from final