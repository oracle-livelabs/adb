# Generate a SQL Test Case for Oracle Support

## Introduction

Use SQL Test Case Builder (`DBMS_SQLDIAG`) to package a SQL statement and related environment details for Oracle Support. In this lab, you create a small workload, identify its `SQL_ID` and plan hash value, export a compressed test case, and transfer the ZIP package to Object Storage. The export excludes table rows.

Estimated Time: 30 minutes

### Objectives

In this lab, you will:

- Create and run a tagged SQL workload.
- Record the `SQL_ID` and plan hash value.
- Export and verify a compressed SQL test case.
- Transfer the ZIP file and attach it to an Oracle Support Service Request.

### Prerequisites

- Log in to SQL Developer Desktop as the ADMIN user.
- A database account with the `ADVISOR` role, access to `V$SQL` and `V$SQL_TESTCASES`, and read/write access to `SQL_TCB_DIR`.
- For the transfer task, access to an Object Storage bucket where you can create a read/write pre-authenticated request.
- The setup block drops and recreates `LL_TCB_ORDERS`. Run it only in your lab schema.

## Task 1: Create a Test Workload

Create a small orders table, gather optimizer statistics, and run the tagged query that you will export.

1. Create the lab table and gather statistics by running this script with **Run Script** or **F5**.

    ```sql
    <copy>
    BEGIN
      EXECUTE IMMEDIATE 'DROP TABLE ll_tcb_orders PURGE';
    EXCEPTION
      WHEN OTHERS THEN
        IF SQLCODE != -942 THEN RAISE; END IF;
    END;
    /

    CREATE TABLE ll_tcb_orders NOLOGGING AS
    SELECT level AS order_id,
           MOD(level, 10) AS region_id,
           TRUNC(SYSDATE) - MOD(level, 730) AS order_date,
           CASE WHEN MOD(level, 5) = 0 THEN 'OPEN' ELSE 'CLOSED' END AS order_status,
           ROUND(25 + MOD(level, 10000) / 10, 2) AS order_total
    FROM dual
    CONNECT BY level <= 20000;

    BEGIN
      DBMS_STATS.GATHER_TABLE_STATS(USER, 'LL_TCB_ORDERS');
    END;
    /
    </copy>
    ```

    ![Create the SQL Test Case Builder workload](images/create-tcb-workload.png)

    Confirm that the table is created and the PL/SQL blocks complete successfully.

2. Run the target query in the same SQL Developer connection.

    ```sql
    <copy>
    SELECT /* LL_TCB_TARGET */
           region_id,
           order_status,
           COUNT(*) AS order_count,
           SUM(order_total) AS total_amount
    FROM ll_tcb_orders
    WHERE order_date >= TRUNC(SYSDATE) - 180
    GROUP BY region_id, order_status
    ORDER BY region_id, order_status;
    </copy>
    ```

    ![Run the tagged SQL Test Case Builder query](images/run-tcb-query.png)

3. Find the `SQL_ID` and plan hash value for the tagged statement. Record both values.

    ```sql
    <copy>
    SELECT sql_id,
           plan_hash_value,
           last_active_time
    FROM v$sql
    WHERE sql_text LIKE '%LL_TCB_TARGET%'
    ORDER BY last_active_time DESC
    FETCH FIRST 1 ROW ONLY;
    </copy>
    ```

    ![Record the SQL_ID and plan hash value](images/find-tcb-sql-id.png)

## Task 2: Generate and Verify the Test Case

1. Replace the `SQL_ID` and plan hash value with the values recorded in Task 1. Run the block with **Run Script** or **F5**.

    ```sql
    <copy>
    DECLARE
      l_testcase CLOB;
    BEGIN
      DBMS_SQLDIAG.EXPORT_SQL_TESTCASE(
        directory        => 'SQL_TCB_DIR',
        sql_id           => 'REPLACE_WITH_SQL_ID',
        plan_hash_value  => REPLACE_WITH_PLAN_HASH_VALUE,
        exportData       => FALSE,
        testcase_name    => 'LL_TCB_CASE',
        ctrlOptions      => '<parameter name="compress">yes</parameter>',
        testcase         => l_testcase);
    END;
    /
    </copy>
    ```

2. Confirm that the export completed. Replace the `SQL_ID` with the value recorded in Task 1.

    ```sql
    <copy>
    SELECT testcase_name,
           sql_id,
           status,
           creation_date
    FROM v$sql_testcases
    WHERE sql_id = 'REPLACE_WITH_SQL_ID'
    ORDER BY creation_date DESC
    FETCH FIRST 1 ROW ONLY;
    </copy>
    ```

The status should be `COMPLETE`. The compressed test case is written to `SQL_TCB_DIR`. The export includes SQL and environment metadata; because `exportData` is `FALSE`, table rows are not included. Review the package for sensitive identifiers before sharing it.

## Task 3: Transfer the ZIP File and Attach It to Support

1. Find the exported ZIP filename and size. Use the exact filename returned in `OBJECT_NAME` in the upload step.

    ```sql
    <copy>
    SELECT object_name,
           bytes
    FROM DBMS_CLOUD.LIST_FILES('SQL_TCB_DIR:LL_TCB_CASE*');
    </copy>
    ```

    ![List the exported test case files](images/list-tcb-files.png)

2. In the OCI Console, open the Object Storage bucket where you want to place the test case. In **Objects**, open **Actions** and select **Create New Folder**. Name the folder `TCB`.

    ![Open the folder creation menu in Object Storage](images/open-object-storage-folder-menu.png)

    ![Create the TCB folder](images/create-tcb-folder.png)

3. Open the `TCB` folder, open **Actions**, and select **Create Pre-Authenticated Request**.

    ![Create a pre-authenticated request for the TCB folder](images/create-tcb-preauthenticated-request.png)

4. Create a read/write pre-authenticated request for objects with the `TCB/` prefix. Enable object listing, set an expiration, and create the request.

    ![Configure the TCB pre-authenticated request](images/configure-tcb-preauthenticated-request.png)

5. Copy the pre-authenticated request URL from the details dialog. The URL is displayed only when the request is created, so keep it for the upload step.

    ![Copy the pre-authenticated request URL](images/copy-tcb-request-url.png)

6. Paste the URL into `object_uri` and append the `TCB/` prefix and ZIP filename. If Task 3 Step 1 returned a different ZIP filename, use that exact name in both `object_uri` and `file_name`.

    ```sql
    <copy>
    BEGIN
      DBMS_CLOUD.PUT_OBJECT(
        credential_name => NULL,
        object_uri      => '<PASTE_PAR_URL_HERE>TCB/LL_TCB_CASE.zip',
        directory_name  => 'SQL_TCB_DIR',
        file_name       => 'LL_TCB_CASE.zip');
    END;
    /
    </copy>
    ```

    To transfer all files created by the export instead, run this block:

    ```sql
    <copy>
    DECLARE
      CURSOR c1 IS
        SELECT object_name
        FROM DBMS_CLOUD.LIST_FILES(directory_name => 'SQL_TCB_DIR')
        WHERE object_name LIKE 'LL_TCB_CASE%';
    BEGIN
      FOR rec IN c1 LOOP
        DBMS_CLOUD.PUT_OBJECT(
          credential_name => NULL,
          directory_name  => 'SQL_TCB_DIR',
          file_name       => rec.object_name,
          object_uri      => '<PASTE_PAR_URL_HERE>TCB/' || rec.object_name);
      END LOOP;
    END;
    /
    </copy>
    ```

7. In the Object Storage **Objects** page, search for `TCB/`, open the menu for the ZIP file, and select **Download**.

    ![Download the SQL Test Case ZIP file](images/download-tcb-zip.png)

Attach the ZIP file to the relevant Oracle Support Service Request. If you are practicing without an active Service Request, keep the ZIP file for later use.

You may now **proceed to the next lab**.

## Acknowledgements

- **Authors** - Shilpa Sharma, Principal User Assistance Developer
- **Contributors** - Nigel Bayliss, Product Management Architect
- **Last Updated By/Date** - Shilpa Sharma, December 2026
