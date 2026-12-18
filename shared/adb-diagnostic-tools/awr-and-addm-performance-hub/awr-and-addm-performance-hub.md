# Analyze Database Performance with AWR and ADDM

## Introduction

In this lab, you will use AWR to capture database activity before and after a test workload, then use ADDM to analyze the same interval. You will review the report, findings, and recommendation, and compare what each tool shows about the workload.

Estimated Time: 25 minutes

### Objectives

By the end of this lab, you will be able to:

- Capture manual AWR snapshots before and after a workload.
- Generate and review an AWR report for the same interval.
- Review ADDM findings, impact, and recommendation for the interval.
- Compare AWR observations with ADDM's analysis.

### Prerequisites

- An Autonomous AI Database instance with Performance Hub and the `ll_ph_orders` table available.
- SQL Developer configured to connect to the instance.
- Log in to SQL Developer as the ADMIN user.

## AWR and ADDM in This Lab

| Tool | What it provides | How you use it here |
| --- | --- | --- |
| AWR | Historical snapshots of database activity and workload statistics. | Capture before and after snapshots, then generate an AWR report for the workload interval. |
| ADDM | A diagnosis of AWR data, including findings, impact, and recommendations. | Analyze the same interval and review the findings and recommendation alongside the AWR report. |

## Task 1: Capture an AWR Snapshot

An AWR report uses before and after snapshots to define the reporting period. The database takes snapshots automatically every hour by default. To capture a specific workload or test period, take manual snapshots.

In the SQL Developer session, note the current time and run the following statement. Record the snapshot ID returned:

```sql
<copy>
select dbms_workload_repository.create_snapshot() from dual;
</copy>
```

## Task 2: Run a Test Workload

Run the following PL/SQL block in SQL Developer as ADMIN to generate the workload:

```sql
<copy>
DECLARE
  n NUMBER;
  v NUMBER;
BEGIN
  FOR n IN 1..5
  LOOP
    SELECT /* LL_PERFORMANCE_HUB_TARGET_2 */
           ROUND(SUM(LN(a.order_total)), 2) AS total_work
    INTO   v
    FROM   ll_ph_orders a, ll_ph_orders b
    WHERE  a.order_date >= TRUNC(SYSDATE) - 180
    AND    b.customer_id = 5
    AND    a.customer_id <= b.customer_id;
  END LOOP;
END;
/
</copy>
```

## Task 3: Capture a Second AWR Snapshot

After the workload finishes, run the same snapshot statement again in the SQL Developer session. Note the current time and record the snapshot ID returned:

```sql
<copy>
select dbms_workload_repository.create_snapshot() from dual;
</copy>
```

## Task 4: Generate and Download an AWR Report

1. Open **Performance Hub** for the Autonomous AI Database instance. Select **Reports**, then **Automatic Workload Repository**. Choose the before and after snapshots using the times or snapshot IDs you recorded.

    ![Performance Hub Reports menu with Automatic Workload Repository selected](files/awr-report-menu.png)

    ![AWR report form showing example start and end snapshots](files/awr-report-snapshot-selection.png)

2. Download and view the HTML report.

## Task 5: View ADDM for the Same Workload Period

1. In **Performance Hub**, click **ADDM** and choose a task name from the drop-down list. Confirm that the task includes a snapshot ID you recorded and at least one finding. In the example shown, the initial snapshot ID is 173; your snapshot ID will likely be different.

    ![ADDM task showing the analysis period, findings, and Top SQL Statements entry](files/addm-task-findings.png)

2. Click **Top SQL Statements** to view the findings.

Record the finding that contributed the most database time and ADDM's recommendation. Treat the recommendation as a diagnostic lead, and validate it before making changes.

## Task 6: Compare the Results

Use the same workload interval for both tools and complete the comparison below.

| Question | Your observation |
| --- | --- |
| What workload peak or wait class changed between the before and after snapshots in the AWR report? |  |
| Which SQL or activity was most visible after the workload? |  |
| What was the top ADDM finding and its estimated impact? |  |
| What recommendation did ADDM provide? |  |
| How did ADDM explain the change shown by AWR? |  |

AWR shows what happened during the selected interval. ADDM uses that historical evidence to explain the main performance contributors and suggest next steps.

You may now **proceed to the next lab**.

## Acknowledgements

- **Authors** - Shilpa Sharma, Principal User Assistance Developer
- **Contributors** - Nigel Bayliss, Product Management Architect
- **Last Updated By/Date** - Shilpa Sharma, December 2026
