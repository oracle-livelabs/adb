# Generate ASH Reports

## Introduction

Active Session History (ASH) samples active database sessions at regular intervals. An ASH report helps you investigate transient performance problems by showing where sessions spent time, which SQL statements were active, and which wait classes or services contributed to the workload.

Estimated Time: 25 minutes

### Objectives

In this lab, you will:

- Create a moderate test workload that produces ASH samples.
- Use Performance Hub to explore ASH Analytics by SQL ID, wait class, and user.
- Generate an HTML ASH report for the workload SQL statement.
- Remove the demonstration objects after completing the lab.

### Prerequisites

- An available Oracle Autonomous AI Database instance.
- Log in to SQL Developer as the ADMIN user.

## Task 1: Create an ASH Workload

1. In SQL Developer as ADMIN, run the setup script below. It recreates the demonstration tables and gathers optimizer statistics. Run it only in this lab database.

    ```sql
    <copy>
    BEGIN
      EXECUTE IMMEDIATE 'DROP TABLE ll_ash_orders PURGE';
    EXCEPTION
      WHEN OTHERS THEN
        IF SQLCODE != -942 THEN RAISE; END IF;
    END;
    /

    BEGIN
      EXECUTE IMMEDIATE 'DROP TABLE ll_ash_customers PURGE';
    EXCEPTION
      WHEN OTHERS THEN
        IF SQLCODE != -942 THEN RAISE; END IF;
    END;
    /

    CREATE TABLE ll_ash_customers AS
    SELECT LEVEL AS customer_id,
           CASE MOD(LEVEL, 5)
             WHEN 0 THEN 'NORTHEAST'
             WHEN 1 THEN 'SOUTHEAST'
             WHEN 2 THEN 'MIDWEST'
             WHEN 3 THEN 'SOUTHWEST'
             ELSE 'WEST'
           END AS region
    FROM dual
    CONNECT BY LEVEL <= 50000;

    CREATE TABLE ll_ash_orders AS
    SELECT MOD(LEVEL - 1, 50000) + 1 AS customer_id,
           TRUNC(SYSDATE) - MOD(LEVEL, 730) AS order_date,
           CASE MOD(LEVEL, 3)
             WHEN 0 THEN 'NEW'
             WHEN 1 THEN 'SHIPPED'
             ELSE 'CLOSED'
           END AS order_status,
           ROUND(25 + DBMS_RANDOM.VALUE(0, 5000), 2) AS order_total
    FROM dual
    CONNECT BY LEVEL <= 600000;

    BEGIN
      DBMS_STATS.GATHER_TABLE_STATS(USER, 'LL_ASH_CUSTOMERS');
      DBMS_STATS.GATHER_TABLE_STATS(USER, 'LL_ASH_ORDERS');
    END;
    /
    </copy>
    ```

    ![Create the ASH demonstration objects](images/create-ash-demo-objects.png " ")

2. Run the workload query below. The row multiplier helps the query run long enough to produce several ASH samples, while the `LL_ASH_TARGET` comment makes the statement easy to identify later.

    ```sql
    <copy>
    SELECT /* LL_ASH_TARGET */
           c.region,
           o.order_status,
           COUNT(*) AS order_count,
           ROUND(SUM(o.order_total), 2) AS total_revenue
    FROM   ll_ash_orders o
    JOIN   ll_ash_customers c
           ON c.customer_id = o.customer_id
    JOIN   (SELECT LEVEL AS n FROM dual CONNECT BY LEVEL <= 100) multiplier
           ON multiplier.n >= 1
    WHERE  o.order_date >= TRUNC(SYSDATE) - 180
    GROUP  BY c.region, o.order_status
    ORDER  BY c.region, o.order_status;
    </copy>
    ```

    ![Run the tagged ASH workload query](images/run-ash-workload-query.png " ")

    > **Note:** If the query finishes too quickly, run it again and increase the multiplier from 100 to 200.

3. Run the query below immediately after the workload query. Record the returned SQL ID for use later in the lab.

    ```sql
    <copy>
    SELECT sql_id,
           child_number,
           elapsed_time,
           executions,
           last_active_time,
           sql_text
    FROM   v$sql
    WHERE  sql_text LIKE '%LL_ASH_TARGET%'
    AND    sql_text NOT LIKE '%v$sql%'
    ORDER  BY last_active_time DESC
    FETCH FIRST 1 ROW ONLY;
    </copy>
    ```

    ![Find and record the workload SQL ID](images/find-workload-sql-id.png " ")

## Task 2: Explore ASH Analytics

1. In the OCI Console, open the details page for your Autonomous AI Database, and then click **Performance Hub**.

    ![Open Performance Hub](images/open-performance-hub.png " ")

2. Performance Hub opens with **ASH Analytics** displayed by default and shows ASH data for the last hour.

    ![Performance Hub activity summary](images/performance-hub-activity-summary.png " ")

3. Use **Quick Select** to choose a predefined period. If necessary, select **Custom**.

    ![Choose an ASH time range](images/choose-ash-time-range.png " ")

4. For a custom interval, enter a start and end time that includes the workload execution, and then click **Apply**.

    ![Apply a custom ASH time range](images/apply-custom-ash-time-range.png " ")

5. Scroll to **ASH Analytics** and confirm that the workload appears as a spike in the Activity Summary. Review average active sessions, CPU and wait activity, top SQL IDs, wait classes, users, services, modules, and sessions.

    ![Review average active sessions](images/review-average-active-sessions.png " ")

6. Review the **SQL ID** and **User Session** views. Apply filters or select another dimension, such as Wait Class, Consumer Group, User Name, Service, or Module, to analyze the activity from another perspective.

    ![Review SQL ID and user session activity](images/review-sql-id-and-session.png " ")

7. Click the workload SQL ID hyperlink. On the SQL details page, use the following tabs:

    - **Summary** shows SQL text, source information, execution plans, and performance metrics.
    - **ASH Analytics** shows sampled session activity for the SQL statement.
    - **Execution Statistics** shows plan and execution details.
    - **SQL Monitoring** shows monitored executions when available.
    - **SQL Text** shows the complete statement.

    ![Review the SQL details summary](images/review-sql-details-summary.png " ")

    ![Review SQL ASH Analytics](images/review-sql-ash-analytics.png " ")

    ![Review SQL execution statistics](images/review-sql-execution-statistics.png " ")

8. Return to ASH Analytics, select the **Wait Class** dimension, and review the session activity.

9. Click a **User Session** hyperlink to inspect its server, client, service, SQL ID, wait class, and activity details.

    ![Review user session details](images/review-user-session-details.png " ")

    ![Review the session ASH Analytics tab](images/review-session-ash-analytics.png " ")

10. Review the session **Metrics** and **SQL Monitor** tabs when those data are available.

    ![Review session metrics](images/review-session-metrics.png " ")

    ![Review session SQL Monitor information](images/review-session-sql-monitor.png " ")

    > **Note:** If the workload SQL ID is not visible, widen the time range and rerun the workload.

## Task 3: Generate an HTML ASH Report

1. Replace `REPLACE_WITH_SQL_ID` with the SQL ID recorded in Task 1.

2. Run the following script in SQL Developer using **Run Script** or **F5**. Run it soon after the workload so the report interval includes the activity.

    ```sql
    <copy>
    SET ECHO OFF FEEDBACK OFF VERIFY OFF HEADING OFF PAGESIZE 0
    SET LINESIZE 32767 TRIMSPOOL ON LONG 1000000 LONGCHUNKSIZE 32767

    VARIABLE l_dbid NUMBER
    VARIABLE l_inst_num NUMBER

    BEGIN
      SELECT dbid INTO :l_dbid FROM v$database;
      SELECT instance_number INTO :l_inst_num FROM v$instance;
    END;
    /

    SPOOL ash_report.html

    SELECT output
    FROM TABLE(DBMS_WORKLOAD_REPOSITORY.ASH_REPORT_HTML(
      l_dbid     => :l_dbid,
      l_inst_num => :l_inst_num,
      l_btime    => SYSDATE - (15 / 1440),
      l_etime    => SYSDATE,
      l_sql_id   => 'REPLACE_WITH_SQL_ID'));

    SPOOL OFF
    </copy>
    ```

3. Open `ash_report.html` in a browser and confirm that it covers the workload interval and SQL ID.
## Task 4: Prepare the Report

A useful ASH report enables another engineer to understand the execution without rerunning the workload. Review the report for the following information:

| Report area | What to look for |
| --- | --- |
| Activity over time | Periods with a high average number of active sessions and changes during the workload interval. |
| Wait classes | Whether sessions spent time on CPU, User I/O, concurrency, or another wait class. |
| SQL identifiers | SQL statements contributing the most active sessions, including `LL_ASH_TARGET`. |
| Sessions and users | Users, services, modules, or sessions associated with the activity. |

## Task 5: Clean Up

When you finish the lab, run the following cleanup script in the same lab database.

```sql
<copy>
DROP TABLE ll_ash_orders PURGE;
DROP TABLE ll_ash_customers PURGE;
</copy>
```

You may now **proceed to the next lab**.

## Acknowledgements

- **Authors** - Shilpa Sharma, Principal User Assistance Developer
- **Contributors** - Nigel Bayliss, Product Management Architect
- **Last Updated By/Date** - Shilpa Sharma, December 2026
