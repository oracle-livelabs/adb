# Lab 4: Add business meaning with AI Enrichment

Estimated Time: **12 minutes**

## Introduction

You asked about customer interest in Lab 3. Now give Codex the business
definitions it needs to answer the same question. Use AI Enrichment to review
and save descriptions for the local digital, product, and returns tables.
Lab 5 uses these same descriptions to build a governed model.

### Objectives

* Review the AI-generated descriptions for the three local tables.
* Save the rules for measuring interest, joining product labels, and counting returns.
* Ask the original question again and verify the result.

## Task 1: Open AI Enrichment

Keep the Codex task from Lab 3 open. The AI profile is already configured.

1. In Data Studio, choose **Data > Database**. Expand your connected database,
    then **PEAKGEAR&#95;USER > Tables**.
2. Select **LAB&#95;DIGITAL&#95;INTENT&#95;RAW&#95;T**. Click **AI Enrichment**
    and wait for the descriptions to appear.
3. Confirm that the dialog shows the table you selected. Use Task 2 to review
    its description, then repeat for the products and returns tables.

## Task 2: Review and save the descriptions

Keep accurate AI-generated descriptions. Read the example for each table to
check that its **table description** covers the business rules. If a rule is
missing or the generated text conflicts with it, use **Copy** to replace the
table description with the prepared text. The table description holds the
rules for this exercise. You can keep the generated column descriptions.

### Digital interactions

For **LAB&#95;DIGITAL&#95;INTENT&#95;RAW&#95;T**, check the event grain,
interest metric, month and product lookup.

~~~text
<copy>
Each row is one digital interaction. Customer interest counts digital
events with a non-null PRODUCT_ID. Report events without PRODUCT_ID
separately for the same month. "Right now" means the latest completed
calendar month present in EVENT_TS, excluding the database's current and
future months. Count events by PRODUCT_ID before joining
LAB_PRODUCTS_RAW_T on PRODUCT_ID to display PRODUCT_NAME. Verify that
the product catalog has one row per product. Keep unmatched product names
unknown. The table is a local snapshot of the connected source.
</copy>
~~~

### Product catalog

For **LAB&#95;PRODUCTS&#95;RAW&#95;T**, check the shared key, display name,
and category hierarchy.

~~~text
<copy>
The product catalog has one row per PRODUCT_ID. PRODUCT_ID is the shared
join key for digital events and returns. Use PRODUCT_NAME as the display
label and CATEGORY_NAME to roll products up to categories. The table is a
local snapshot of the connected source.
</copy>
~~~

### Operational returns

For **LAB&#95;RETURNS&#95;RAW&#95;T**, check the row grain, returned-units
measure, time column, and aggregation.

~~~text
<copy>
Each row is an operational return event for a product and store at
RETURN_CREATED_AT. SUM(RETURN_QTY) measures returned units. Group by
PRODUCT_ID and calendar month before comparing returns with digital
events. Join to LAB_PRODUCTS_RAW_T on PRODUCT_ID for business labels.
Returned units represent return volume. The table is a local snapshot
of the connected source.
</copy>
~~~

Click **Save** once for each table and wait for the dialog to close before
opening the next one. If generation or Save fails, see **Need Help?**.

## Task 3: Verify the saved descriptions

Reopen each table in **Data > Database** and check the **Description**
in **Overview**. Confirm the reviewed business rules are still present.

Optionally, use **SQL Worksheet** as PEAKGEAR&#95;USER to check the saved
table and column comments. A row with an empty COLUMN&#95;NAME is a table
description.

~~~sql
<copy>
WITH saved_descriptions AS (
    SELECT table_name, CAST(NULL AS VARCHAR2(128)) AS column_name, comments
    FROM user_tab_comments
    WHERE table_type = 'TABLE'
    UNION ALL
    SELECT table_name, column_name, comments
    FROM user_col_comments
)
SELECT table_name, column_name, comments AS description
FROM saved_descriptions
WHERE table_name IN ('LAB_DIGITAL_INTENT_RAW_T',
                     'LAB_PRODUCTS_RAW_T',
                     'LAB_RETURNS_RAW_T')
  AND TRIM(comments) IS NOT NULL
ORDER BY table_name, column_name NULLS FIRST;
</copy>
~~~

Expect a saved table description for each of the three tables. Check the
metric, period, and joins in the returned text.

## Task 4: Repeat the same question

In the Codex task from Lab 3, ask the original question again.

~~~text
<copy>
Which products are customers interested in right now?
</copy>
~~~

**Expected result:** Codex reads the saved descriptions and returns up to five
product names and digital-event counts for the latest completed month present
in your local snapshot. It states the month and reports events without a
product ID separately. The result comes from the data in your reservation.

If Codex identifies a missing business definition, verify that description in
Data Studio, save it, and ask the question again. If a query is still running,
wait for the result. If it times out, retain the error and see **Need Help?**.

### Checkpoint

The three tables have reviewed, saved descriptions, and Codex uses them to
answer the original question. Continue in the same Codex task for Lab 5.

## Learn More

* [Oracle Data Studio Guide](https://docs.oracle.com/en/cloud/paas/autonomous-database/data-studio-guide/)

## Acknowledgements

* **Author** - Oracle AI Lakehouse Workshop Team
* **Last Updated By/Date** - Oracle AI Lakehouse Workshop Team, December 2026
