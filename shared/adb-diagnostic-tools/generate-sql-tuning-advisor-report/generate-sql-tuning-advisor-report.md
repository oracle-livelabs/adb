# Generate a SQL Tuning Advisor Report

## Introduction

In this lab, you create a small test workload in Oracle Autonomous AI Database Serverless, run SQL Tuning Advisor, and save its report. You then learn how to attach the report to an Oracle Support Service Request. This lab focuses on report generation and handoff; detailed analysis of the recommendations is not required.

Estimated Time: 20 minutes

### Objectives

In this lab, you will:

- Create and run a test SQL workload.
- Generate a SQL Tuning Advisor report.
- Save the report and attach it to an Oracle Support Service Request when needed.
- Remove the lab table after completing the lab.

### Prerequisites

- You have completed the previous labs to provision an Oracle Autonomous AI Database.
- Log in to SQL Developer as the ADMIN user in a non-production lab database.
- Your database account has the `ADVISOR` privilege.
- Run the workload in a non-production lab schema. The setup script recreates the `LL_STA_ORDERS` table.
- To complete the Support handoff task, you have access to the relevant Oracle Support Service Request.

## Task 1: Create a Test Workload

1. Open SQL Developer Desktop and connect as ADMIN to your non-production Autonomous AI Database.

2. In the SQL Developer worksheet, run the following setup script with **Run Script** or **F5**. It recreates `LL_STA_ORDERS`, populates it with sample data, and gathers optimizer statistics.

    ```sql
    <copy>
    -- Run only in a non-production lab schema.
    -- This script recreates LL_STA_ORDERS.
    BEGIN
      EXECUTE IMMEDIATE 'DROP TABLE ll_sta_orders';
    EXCEPTION
      WHEN OTHERS THEN
        IF SQLCODE != -942 THEN RAISE; END IF;
    END;
    /
    
    CREATE TABLE ll_sta_orders NOLOGGING AS
    SELECT level AS order_id,
           MOD(level, 10) AS region_id,
           TRUNC(SYSDATE) - MOD(level, 730) AS order_date,
           CASE WHEN MOD(level, 5) = 0 THEN 'OPEN' ELSE 'CLOSED' END AS order_status,
           ROUND(25 + MOD(level, 10000) / 10, 2) AS order_total
    FROM dual
    CONNECT BY level <= 100000;
    
    BEGIN
      DBMS_STATS.GATHER_TABLE_STATS(USER, 'LL_STA_ORDERS');
    END;
    /
    </copy>
    ```

    > **Note:** Run this script only in your lab schema. Any existing table named `LL_STA_ORDERS` in that schema is dropped.

    Confirm that the Script Output reports that `LL_STA_ORDERS` was created and the PL/SQL blocks completed successfully.

    ![Create the SQL Tuning Advisor test workload](images/create-sql-tuning-workload.png " ")

3. Run the following target query. This is the statement SQL Tuning Advisor will analyze.

    ```sql
    <copy>
    SELECT /* LL_STA_TARGET */
           region_id,
           order_status,
           COUNT(*) AS order_count,
           SUM(order_total) AS total_amount
    FROM ll_sta_orders
    WHERE order_date >= TRUNC(SYSDATE) - 180
    GROUP BY region_id, order_status
    ORDER BY region_id, order_status;
    </copy>
    ```

    Confirm that the query returns the grouped order data.

    ![Run the target SQL statement for SQL Tuning Advisor](images/run-sql-tuning-target.png " ")

## Task 2: Generate the SQL Tuning Advisor Report

1. In the same SQL Developer worksheet, use the following inline report script. It creates and runs the tuning task and writes the report to the `SPOOL` file.

2. Review the `SPOOL` command. By default, it writes `SQL_Tuning_Advisor_Report.txt` to the current output folder. To choose another location, replace the filename with a full path to an existing local folder, for example:

    ```sql
    <copy>
    SPOOL C:\LiveLabsNew\SQL_Tuning_Advisor_Report.txt
    </copy>
    ```

3. Before running the report script, update the `SPOOL` path if needed. Run it using **Run Script** or **F5**. Do not use **Run Statement**, because it uses `VAR`, `SET`, and `SPOOL` commands.

    ```sql
    <copy>
    -- Run in SQL Developer Desktop using Run Script (F5).
    VAR task_name VARCHAR2(30)
    SET ECHO OFF
    SET FEEDBACK OFF
    SET VERIFY OFF
    SET HEADING OFF
    SET PAGESIZE 0
    SET LINESIZE 200
    SET LONG 1000000
    -- Use a full path to an existing local folder if required.
    SPOOL SQL_Tuning_Advisor_Report.txt
    
    DECLARE
      statement_text CLOB := q'[
    SELECT /* LL_STA_TARGET */
           region_id,
           order_status,
           COUNT(*) AS order_count,
           SUM(order_total) AS total_amount
    FROM ll_sta_orders
    WHERE order_date >= TRUNC(SYSDATE) - 180
    GROUP BY region_id, order_status
    ORDER BY region_id, order_status
    ]';
    BEGIN
      :task_name := DBMS_SQLTUNE.CREATE_TUNING_TASK(
        sql_text   => statement_text,
        time_limit => 120);
    END;
    /
    
    BEGIN
      DBMS_SQLTUNE.EXECUTE_TUNING_TASK(:task_name);
    END;
    /
    
    SELECT DBMS_SQLTUNE.REPORT_TUNING_TASK(
             :task_name, 'TEXT', 'ALL', 'ALL') AS report
    FROM dual;
    SPOOL OFF
    </copy>
    ```

4. The script creates a tuning task for the target query, executes the task with a time limit of 120 seconds, and writes the text report to the spool file.

    Confirm that the report displays a **GENERAL INFORMATION SECTION** and that **Completion Status** is `COMPLETED`.

    ![Generate and review the SQL Tuning Advisor report](images/generate-sql-tuning-report.png " ")

5. Open `SQL_Tuning_Advisor_Report.txt` in a text editor and confirm that it contains the report for the `LL_STA_TARGET` statement. Keep the report for the next task.

## Task 3: Attach the Report to Oracle Support

1. If you are collecting this report for an issue being investigated by Oracle Support, open the Service Request for that issue.

2. Attach `SQL_Tuning_Advisor_Report.txt` to the Service Request. If you are completing this lab only for practice, retain the report locally; a new Service Request is not required.

## Task 4: Clean Up

1. When you finish, run the cleanup statement below in the same lab schema as ADMIN.

    ```sql
    <copy>
    DROP TABLE ll_sta_orders;
    </copy>
    ```

2. Remove the local report if you no longer need it.

You may now **proceed to the next lab**.

## Acknowledgements

- **Authors** - Shilpa Sharma, Principal User Assistance Developer
- **Contributors** - Nigel Bayliss, Product Management Architect
- **Last Updated By/Date** - Shilpa Sharma, December 2026
