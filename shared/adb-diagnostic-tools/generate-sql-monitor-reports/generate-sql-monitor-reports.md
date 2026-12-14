# Generate SQL Monitor Reports

## Introduction

SQL Monitor provides execution-level details for long-running and parallel SQL statements. It shows the execution timeline, waits, row-source progress, estimated and actual row counts, I/O activity, and execution-plan hot spots. In this lab, you revisit the `LL_PH_ORDERS` workload from the earlier Introduction to Performance Hub lab, examine its execution in Performance Hub, and save an active HTML report for later analysis or an Oracle Support request.

Estimated Time: 20 minutes

### Objectives

In this lab, you will:

- Locate the monitored `LL_PH_ORDERS` execution in Performance Hub.
- Review plan statistics and execution activity.
- Save an active SQL Monitor report from the user interface.

### Prerequisites

- An available Oracle Autonomous AI Database instance.
- Completion of the earlier Introduction to Performance Hub lab in the same Autonomous AI Database, with `LL_PH_ORDERS` created in the `ADMIN` schema.
- Log in as the `ADMIN` user in SQL Developer.

## Task 1: Review the SQL Monitor Report

1. In the OCI Console, open the details page for your Autonomous AI Database.

2. Click **Performance Hub**.

    ![Open Performance Hub from the database details page](images/open-performance-hub.png " ")

3. Performance Hub opens with **ASH Analytics** selected by default.

    ![Performance Hub with ASH Analytics selected](images/performance-hub-ash-analytics.png " ")

4. In **Activity Summary**, select the period when the workload was active, then review the SQL statements listed below the chart.

    ![Review Activity Summary and SQL Monitoring](images/review-activity-summary.png " ")

5. Locate the SQL statement that uses `LL_PH_ORDERS`. Confirm its SQL ID, duration, status, database time, and I/O requests. Hover over **SQL Text** to confirm the statement, then click the SQL ID.

    ![Confirm the SQL text and open its SQL ID](images/open-monitored-sql.png " ")

6. On **Plan Statistics**, compare estimated and actual row counts. Review I/O requests and identify the plan lines with the most activity.

    ![Review SQL Monitor plan statistics](images/review-plan-statistics.png " ")

## Task 2: Save the SQL Monitor Report

1. With the SQL Monitor report open, click **Save Report** in the upper-right corner.

    ![Save the SQL Monitor report](images/save-report-button.png " ")

2. Open the saved HTML file and confirm that it loads and includes the execution details before sharing it with Oracle Support.

You may now **proceed to the next lab**.

## Acknowledgements

- **Authors** - Shilpa Sharma, Principal User Assistance Developer
- **Contributors** - Nigel Bayliss, Product Management Architect
- **Last Updated By/Date** - Shilpa Sharma, December 2026
