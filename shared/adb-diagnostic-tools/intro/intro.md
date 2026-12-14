# Introduction

## **About this Workshop**

Autonomous Database automates many tasks to improve performance and address performance regressions, but some issues need further investigation. This LiveLab introduces diagnostic tools that help you characterize a performance problem, collect useful evidence, and work with Oracle Support to reach a resolution.

A structured process helps you avoid guesswork. Start with a specific, repeatable business function, SQL statement, or workload, even when performance seems poor throughout the application. Measuring the same workload before and after a change helps you assess fixes and workarounds. Review the evidence before changing configuration or adding ECPUs, and begin with high-level monitoring and the least intrusive tools.

### **Overall Approach**

1. **Characterize the performance issue.** Describe its impact and identify a specific business function, workload, or SQL statement that demonstrates the problem.
2. **Check common configuration factors.** Review client connections, services, parallelism, and optimizer statistics.
3. **Start with Performance Hub.** Use its high-level view to understand database load and focus the investigation.
4. **Follow the evidence.** Use the findings to focus on a workload, business function, or SQL statement.
5. **Create an Oracle Support service request (SR).** Describe the problem, its impact, and what you have observed.
6. **Upload relevant diagnostic information.** Include evidence for the period when the issue occurred.
7. **Work with Oracle Support.** Use the findings to investigate and resolve the issue.

### **Characterize the Performance Issue**

Choose a specific example of the problem, such as a workflow, business function, application module, or SQL statement. Do this even if users report that the whole application is slow. Use the following questions to describe the issue:

- **When does it happen?** Record the time of day, whether the problem is intermittent or continuous, and whether performance was previously acceptable or changed recently.
- **How large is the performance gap?** Record current performance, the target, and the difference from a known-good result. Base the target on a service-level agreement (SLA) or a realistic comparison for the system.
- **Is the comparison like-for-like?** Compare equivalent data volumes and physical schemas. Use a prior production period or a test environment as an objective reference when available.
- **What resources are busy?** During the slowdown, check database CPU and I/O in Performance Hub, as well as infrastructure and middle-tier metrics.
- **What else was happening?** For intermittent issues, collect diagnostics during both good and poor periods and record what the application and database were doing. Isolate the workload when possible.

### **Initial Checks**

Before using the diagnostic tools, review common configuration factors that can affect performance.

#### **Database Connection and Network Considerations**

- **Connection type:** TLS can have slightly lower latency than mTLS. Choose the connection type based on application requirements and customer preference. See [Connecting to an Autonomous AI Database instance](https://docs.oracle.com/en-us/iaas/autonomous-database-serverless/doc/connect-introduction.html).
- **Frequent network roundtrips:** Applications that make many roundtrips can benefit from [TCP Fast Open (TFO)](https://docs.oracle.com/en/cloud/paas/autonomous-database/serverless/adbsb/low-latency-connections.html). Review availability-domain placement to help reduce connection latency.
- **Client prefetch:** Check whether the client supports `CLIENT_PREFETCH_ROWS`. For Oracle clients older than RU 19.17, configure the prefetch size with the `<prefetch>` tag in `oraaccess.xml`. See [Autonomous Database initialization parameters](https://docs.oracle.com/en/cloud/paas/autonomous-database/serverless/adbsb/autonomous-initialization-parameters.html#GUID-0C788662-FAF6-44C5-9206-DED6A9020EC3).
- **Database service:** Choose a service that fits the workload. `LOW` generally suits OLTP workloads; `TPURGENT` can be used when some parallel operations are needed; `HIGH` and `MEDIUM` generally suit bulk SQL and data warehouse workloads that benefit from parallel execution. See [Database service names](https://docs.oracle.com/en-us/iaas/autonomous-database-serverless/doc/predefined-database-services-names.html#ADBSB-GUID-610D50B3-A0F0-4059-B940-324E305C5F55).

#### **Parallelism**

Parallelism is rarely a good quick fix for statements that select or update only a few rows per execution, as is common with many OLTP and high-rate batch workflows. Understand the effects before switching from `LOW` or `TPURGENT` to `HIGH` or `MEDIUM`. `HIGH` and `MEDIUM` are generally better suited to analytics and bulk batch processing. With direct-path bulk inserts, a transaction may need to be committed before the same table can be accessed again; otherwise, an `ORA-12838` error can occur.

#### **Optimizer Statistics**

Plan when and how optimizer statistics are gathered. In many cases, high-frequency statistics gathering manages statistics automatically. After an initial migration, especially for a large database, check that statistics have been gathered fully; a manual check or gather may be needed. If the application has its own statistics-gathering process, you can retain it and disable high-frequency statistics gathering. For details, see [How to Use High-frequency Statistics Gathering](https://blogs.oracle.com/optimizer/how-to-use-highfrequency-statistics-gathering).

### **Summary of Tools for Acquiring Diagnostic Data**

Start with Performance Hub, then choose a diagnostic tool based on what the initial investigation shows. Also check SQL execution rates: one connection can execute many fast SQL statements without generating much overall database load.

| Diagnostic Tool | When to Use It | What It Provides |
| --- | --- | --- |
| [**Autonomous Database Performance Hub**](https://docs.oracle.com/en/cloud/paas/autonomous-database/serverless/adbsb/performance-hub.html) | Characterize an issue and perform an initial investigation. If individual SQL statements are long-running, download a SQL Monitor report. | A central view of database performance, workload activity, SQL, waits, CPU, I/O, ASH, and ADDM recommendations. |
| [**Automatic Workload Repository (AWR) Reports**](https://docs.oracle.com/en/database/oracle/oracle-database/23/tgdba/generating-automatic-workload-repository-reports.html) | Investigate a poorly performing workload, especially when CPU, I/O, or wait activity is high. Compare good and poor periods or like-for-like systems, and isolate the workload when possible. | Overall database health and load, workload and SQL data, and the statements consuming the most time or resources. |
| [**ADDM (Automatic Database Diagnostic Monitor)**](https://docs.oracle.com/en/database/oracle/oracle-database/23/tgdba/automatic-database-diagnostic-monitor.html) | When root-cause analysis and recommendations are needed. | Analyzes AWR data and provides findings, impact, and corrective recommendations. |
| [**Active Session History (ASH)**](https://docs.oracle.com/en/database/oracle/oracle-database/23/tgdba/analyzing-sampled-data.html) | Investigate transient issues and active workload behavior. | Session-level activity history for diagnosing waits, bottlenecks, and workload patterns. |
| [**Instance Details (Middle-Tier Servers)**](https://docs.oracle.com/en/cloud/paas/oci-apm/observability-admin/view-instance-details.html) | Review application or middle-tier performance metrics. | CPU, memory, and other infrastructure metrics that can affect application performance. |
| [**SQL Monitor Report**](https://docs.oracle.com/en/database/oracle/oracle-database/23/tgsql/monitoring-database-operations.html) | When AWR or Performance Hub identifies a poorly performing SQL statement. | Execution plan statistics, progress, waits, resource use, and runtime behavior for one SQL statement. |
| [**SQL Tuning Advisor**](https://docs.oracle.com/en/database/oracle/oracle-database/23/tgsql/sql-tuning-advisor.html) | When AWR or Performance Hub identifies a poorly performing SQL statement or a suspected inefficient execution plan. | Test-executes a statement with a suspected poor execution plan and may identify a better plan. |
| [**`DBMS_SQLDIAG.REPORT_SQL`**](https://docs.oracle.com/en/database/oracle/oracle-database/26/arpls/DBMS_SQLDIAG.html) | When AWR, ASH, ADDM, or Performance Hub identifies a poorly performing SQL statement. | Captures detailed optimizer statistics and schema information related to the SQL statement. It is similar to SQLHC and is built into the database. |
| [**SQLHC (SQL Health Check)**](https://support.oracle.com/epmos/faces/DocumentDisplay?id=1366133.1%20%28My%20Oracle%20Support%29) | When AWR or Performance Hub identifies a poorly performing SQL statement and Oracle Support assistance is needed. | Collects optimizer, statistics, metadata, and execution-plan information for SQL diagnostics. |
| [**OCIPING**](https://support.oracle.com/epmos/faces/DocumentDisplay?id=2064368.*) | When network latency between database clients and the database is suspected. | Measures SQL*Net/network latency and connectivity. |
| **SQL Trace (advanced)** | For detailed performance information about a workload running through one database connection. | Isolates a connection's activity from other workloads to investigate a busy database. See [Perform SQL Tracing on Autonomous AI Database](https://docs.oracle.com/en-us/iaas/autonomous-database-serverless/doc/application-tracing.html). |
| **SQL Test Case Builder (advanced)** | When a SQL execution plan must be reproduced in another environment, including for Oracle Support. | Captures schema information for a SQL statement so its execution plan can be reproduced. |

Estimated Workshop Time: 3 hours

### **Objectives**

- Access monitoring views/tools in Autonomous AI Database (Database Actions/Console and performance-related views).
- Review baseline health metrics (CPU, I/O, storage, sessions, concurrency, wait events) to understand overall workload behavior.
- Identify top contributors by analyzing top SQL, high-load sessions, and expensive operations.
- Drill down with diagnostics (ASH/ADDM/AWR-style insights available in Autonomous) to pinpoint root causes.
- Capture and export evidence (performance reports, SQL details, metrics snapshots) for tuning actions or support escalation.
- Summarize findings and next steps (recommended SQL tuning, indexing, workload changes, or configuration guidance).

### **Prerequisites**

This workshop requires an Oracle Cloud account. You may use your existing account or create one in the following lab.

**<i>Note: Oracle Analytics Cloud (OAC) is not available with Oracle Cloud Free Tier (Always Free), nor is it supported in Oracle LiveLabs Sandbox hosted environments. If you run this workshop using an Always Free database or LiveLabs Sandbox environment, you can view Labs 1 and 5 on provisioning and using OAC, and later practice these steps on Oracle Autonomous AI Databases in your organization's tenancy.</i>**

Let's begin! If you need to create an account, please click **Get Started** in the **Contents** menu on the left. Otherwise, if you have an existing account, click **Lab 1: Provision Autonomous AI Database**.

### **Learn More**

* [Oracle Autonomous AI Database Serverless Documentation](https://docs.oracle.com/en/cloud/paas/autonomous-data-warehouse-cloud/index.html)

## **Acknowledgements**

- **Authors** - Shilpa Sharma, Principal User Assistance Developer
- **Contributors** - Nigel Bayliss, Product Management Architect
- **Last Updated By/Date** - Shilpa Sharma, December 2026
