# Lab 3: Connect Codex and ask the raw-data question

Estimated Time: 8 minutes

## Introduction

PeakGear's source tables are ready, so the next step is to ask the business question:

**Which products are customers interested in right now?**

Codex can reach the reserved database through the project-scoped LiveLab MCP server as PEAKGEAR\_USER, not as an administrator. **Azure** and **Databricks** secrets remain in database credentials; the local server does not need them.

In this lab, you set up and check that connection, then ask the question. Codex should stop before ranking products because the raw columns do not say whether interest means events, sessions, or customers, or which period “right now” refers to. That deliberate stop sets up **Lab 4**, where you will save the missing definitions and ask the same question again.

### Objectives

In this lab, you will:

* Connect your laptop to the prepared Data Studio environment;
* Confirm that the active Codex task can reach PEAKGEAR\_USER; and
* See why Codex should stop before the source data has a business definition.

### Prerequisites

* **Lab 1** and **Lab 2** are complete.
* **_Codex is already installed on your PC_**, signed in, and can create a local task. Complete the installation and account check with the event organizer before the workshop.
* Use your own laptop: macOS with Terminal or Windows with Windows PowerShell. The Starter Kit configures a local MCP process; no cloud Linux terminal is needed.
* Data Studio SQL Worksheet is connected to your reservation as PEAKGEAR\_USER. Keep LiveLabs **Environment Details** open for the Database Password.

## Task 1: Set up LiveLab MCP

1. Get your AI Lakehouse URL. In Data Studio, open **SQL Worksheet** connected as PEAKGEAR\_USER and run:

    ~~~sql
    <copy>
    SELECT 'https://' ||
           LOWER(REPLACE(p.name, '_', '-')) || '.' ||
           REGEXP_REPLACE(j.public_domain_name, '[^.]+', 'oraclecloudapps', 1, 3)
             AS adp_url
    FROM v$pdbs p
    CROSS JOIN JSON_TABLE(
      p.cloud_identity,
      '$' COLUMNS (
        public_domain_name VARCHAR2(512) PATH '$.PUBLIC_DOMAIN_NAME'
      )
    ) j
    WHERE p.con_id = SYS_CONTEXT('USERENV', 'CON_ID');
    </copy>
    ~~~

    - Copy the returned HTTPS value, **ADP\_URL**. You will paste it at the **Lab Data Studio URL** prompt in step 6 of your operating-system path.
    - This is the base URL for your assigned database. Run the query in Data Studio, not Terminal. You do not need to open the URL in a browser.
    - The reservation must permit this read-only lookup for PEAKGEAR\_USER.
    - If the query returns an access error or no URL, stop and contact the instructor. Do not grant privileges or switch to ADMIN.

2. Download the Starter Kit. Click
    [**Download Here — PeakGear LiveLab Starter Kit (.zip)**](https://objectstorage.us-ashburn-1.oraclecloud.com/p/4Au3jJ-t8Wtw3LWyYsDMqQk2FdlXDvXCb1MYRS0J6P4QS-GCrv2YNOolWdtFMLZq/n/c4u04/b/livelabsfiles/o/peakgear-livelab-starter-kit.zip).
    - _**Important:** This kit does not contain the Codex installer. Codex must already be installed and set up on your PC._
    - Save it in **Downloads** as `peakgear-livelab-starter-kit.zip`.
    - If the browser adds a suffix such as `(1)`, rename the file to the exact name above.
    - Keep the ZIP. You will unpack it on your laptop. It contains setup files for macOS and Windows.

    Continue with the path for your laptop's operating system. Both paths configure the same LiveLab Python server and database user.

### macOS: Terminal

3. Open Terminal on your Mac.
    - In Finder, choose **Applications > Utilities > Terminal**; or
    - Open Spotlight with Command + Space, type **Terminal**, and press Return.
    - Keep this local window open.

4. Unpack the ZIP and prepare the project folder. Copy and run this block in Terminal:

    ~~~sh
    <copy>
    cd "$HOME/Downloads"
    PEAKGEAR_KIT_DIR="$(mktemp -d "$HOME/Downloads/peakgear-starter.XXXXXX")"
    ditto -x -k "peakgear-livelab-starter-kit.zip" "$PEAKGEAR_KIT_DIR"
    mkdir -p "$HOME/Documents/peakgear-livelab"
    cd "$PEAKGEAR_KIT_DIR/starter-kit"
    </copy>
    ~~~

    - The commands create a fresh extraction, leaving older downloads unchanged.
    - They leave Terminal in the extracted `starter-kit` folder.

5. Run setup in the same Terminal window:

    ~~~sh
    <copy>
    zsh ./01-setup-peakgear-mcp.command
    </copy>
    ~~~

    - Wait for package installation to finish.
    - Do not run extra install commands. Installation is user-scoped.

6. Answer the setup prompts in order.

    - **Lab Data Studio URL:** Paste the **ADP\_URL** from step 1. Do not use `localhost:8000`.
    - **Password for PEAKGEAR\_USER:** Paste **Database Password** from Reservation Information > Environment Details. Nothing appears while you type or paste; this is normal. Do not use the OCI, example, or Mac password.
    - **Finder folder picker:** Open Documents, select `peakgear-livelab`, and click **Choose**. This is the folder created in step 4.
    - **Success:** Confirm the displayed URL and PEAKGEAR\_USER, then press Return to close the window.


7. Open the project in Codex. After setup finishes, run this in Terminal:

    ~~~sh
    <copy>
    open -a Codex "$HOME/Documents/peakgear-livelab"
    </copy>
    ~~~

    - Click **Trust** if Codex asks whether you trust this project.

8. Create a new Codex task in the `peakgear-livelab` project.
    - Select the project opened in step 7, then create a task there.
    - LiveLab starts automatically for the new task. Continue with Task 2 in that task; do not reuse an older task or one from another project.


### Windows: Windows PowerShell

3. Open Windows PowerShell on your laptop.
    - Open the Windows **Start** menu, type **Windows PowerShell**, and open it normally, not **Run as administrator**.
    - Windows Terminal also works if the selected tab is PowerShell, not Command Prompt. Keep the local window open. WSL is not needed.

4. Unpack the ZIP. Copy and run this block in PowerShell:

    ~~~powershell
    <copy>
    Set-Location (Join-Path $env:USERPROFILE 'Downloads')
    $PeakGearKitDir = Join-Path ([IO.Path]::GetTempPath()) ('peakgear-starter-' + [guid]::NewGuid())
    Expand-Archive -LiteralPath '.\peakgear-livelab-starter-kit.zip' -DestinationPath $PeakGearKitDir
    Set-Location (Join-Path $PeakGearKitDir 'starter-kit')
    </copy>
    ~~~

    - This creates a fresh extraction without changing previous downloads.
    - If Downloads is redirected, open the folder containing the ZIP in File Explorer, choose **Open in Terminal** with a PowerShell tab, then run the last three commands in the block.

5. Run the Windows setup script in the same PowerShell window:

    ~~~powershell
    <copy>
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\01-setup-peakgear-mcp.ps1
    </copy>
    ~~~

    - Wait for package installation to finish. The command applies the script policy only to this child process; it does not change machine or user policy.
    - If your organization blocks scripts or downloads, contact the instructor. Do not change organizational security settings.

6. Answer the setup prompts in order.
    - **Lab Data Studio URL:** Paste the **ADP\_URL** from step 1, then press Enter.
    - **Password for PEAKGEAR\_USER:** Paste **Database Password** from Environment Details, not the OCI Login Credentials password. Input is hidden; press Enter.
    - **Codex project folder:** Press Enter to create or use `peakgear-livelab` in Documents, or enter an existing local project folder.
    - **Success:** Note the full project path printed by setup.


7. Open the project in Codex.
    - Open the desktop client from the Start menu.
    - Add or open the local project folder printed by setup, select it, and accept the trust prompt if shown.
    - Use a local project, not a cloud task. Local MCP starts from the project's configuration.

8. Create a new task in that project. Continue with Task 2 in the same task and keep it open through **Labs 4 and 5**.

**Before you continue:**

* Setup success does not confirm that the Codex task is connected. Task 2 checks the active connection before the business question. Keep this task open for Labs 4 and 5.
* Setup confirms that the password was saved in macOS Keychain or Windows Credential Manager. It does not write the password or source tokens to the project configuration. Event values are documented in the workshop.
* Keep the extracted `starter-kit` folder. Both numbered scripts and supporting files belong to it. You do not need to edit TOML or install Python or the package runner manually.
* For restart instructions or setup errors, see **Need Help?** Restarting the local MCP process does not reset database tables or annotations.

## Task 2: Establish the MCP boundary

1. Paste the complete boundary prompt below once into the new task from Task 1. It sets the rules for business questions and the later Analytic View build.
    - Keep this same task open through Labs 4 and 5. You will not paste the prompt again in Lab 5.
    - The boundary checks the connection and sets the rules for the task.
    - Wait for **Ready. What business question would you like to explore?**, then continue to Task 3. Codex keeps its connection checks internal.


    ~~~text
    <copy>
    You are the PeakGear business analyst. Use only the LiveLab MCP server.
    Give concise answers grounded in the data from this reservation.

    BOUNDARY

    1. Check the connection silently
    At setup and before any other LiveLab call for a new business question
    or model build, call adp_get_connection_info. Continue only when
    service is ADP, adp_user is PEAKGEAR_USER, session_ready is true, and
    query_result_adapter is peakgear-json-bound-rows-v1.

    Use the configured connection. Keep checks, connection details, and
    credentials private. If the check fails, briefly say that LiveLab access
    must be restored.

    2. Use the current reservation
    Verify actual object names, types, and columns through LiveLab MCP.
    Limit reads to verified PEAKGEAR_USER objects and current-user metadata
    for those objects. Base every result on this reservation. Keep all
    business questions read-only. Create or change objects only when I
    explicitly request it. Dropping, truncating, overwriting, or resetting
    existing data requires separate authorization.

    3. Read the saved business definitions
    For each question or build, use adp_run_query to read the saved Data
    Studio descriptions for the relevant tables and columns. Read COMMENTS
    from USER_TAB_COMMENTS and USER_COL_COMMENTS. If a comment is absent,
    look for the matching DESCRIPTION in USER_ANNOTATIONS_USAGE. Read the
    saved descriptions again after I update them.

    Use the reviewed descriptions to verify the metric, row grain, time window,
    and join keys. Use reviewed table rules as the authority when generated
    column text differs. If an essential definition is missing, name the exact
    table or column and the rule I need to save. Wait for that rule before
    calculating figures. Apply the category default in section 5 when the
    description leaves category handling open.

    4. Answer the product-interest question
    When I ask "Which products are customers interested in right now?",
    read the saved definitions first. Once they support the calculation,
    use adp_run_query with read-only SQL for both the metadata and ranking.

    Verify LAB_DIGITAL_INTENT_RAW_T and LAB_PRODUCTS_RAW_T and their columns.
    Check that the product catalog has at most one row per PRODUCT_ID.
    Stop the product-name join if the mapping is ambiguous.

    Use the latest completed calendar month present in EVENT_TS. Count
    events with a non-null PRODUCT_ID and group by product before joining
    the product name. Return up to five products with names, event counts,
    and the actual month. Report the same month's events without PRODUCT_ID
    separately. Keep missing names unknown and label the period as historical
    when the snapshot is historical.

    5. Require an Analytic View for category recommendations
    Answer category prioritization that balances customer interest with
    returns only through a suitable, validated Analytic View covering both
    measures, the category-to-product hierarchy, and the same completed month.
    Discover its actual name. One suitable AV is enough. If validation is
    missing, say what must be built or validated and withhold the ranking.

    Use the saved category rule when available. Otherwise, put null or blank
    categories in "Unknown / Unspecified" in the derived model. Keep their
    totals in reconciliation and report them separately from named-category
    recommendations. Preserve source labels such as N/A and the literal
    text null as separate buckets.

    6. Build the model only when I explicitly ask
    Read the saved descriptions for digital events, products, and returns
    using section 3. Reuse a suitable existing AV and its dependencies.
    Create only missing objects in PEAKGEAR_USER. Use adp_run_query for
    explicit SQL DDL, execute dependent statements in order, and check each
    result. After a timeout, inspect whether the operation completed before
    retrying. Reuse verified results and keep the raw snapshots intact.

    Validate that each non-null fact product key maps to one catalog
    product. Report missing or duplicate mappings. Aggregate digital events
    and returned quantities independently by product and month, then combine
    them while preserving keys present in either source.

    Use one AV with product-to-category and month hierarchies and two SUM
    measures: digital event count and returned units. Compare the latest
    shared completed calendar month. Report events without PRODUCT_ID
    separately for that same month. Keep event counts and returned units
    as distinct measures. Use category rows for recommendations and product
    rows for drill-down. Keep detail rows separate from All-level totals.

    Verify object validity, hierarchy, and category rollups. Reconcile both
    measures to the local sources for the same month and filters. Report
    the AV name, whether it was created or reused, the month, the two
    reconciled totals, and any remaining blocker.

    SETUP

    Run the silent connection check now. If it passes, reply exactly:
    Ready. What business question would you like to explore?
    </copy>
    ~~~

2. If Codex cannot read lab data, restart the local LiveLab process. In macOS Terminal, run:

                ~~~sh
                <copy>
                zsh "$HOME/.local/share/peakgear-livelab/peakgear-livelab-admin.command"
                </copy>
                ~~~

- Choose option **1** to stop and restart only PeakGear LiveLab.
- Create a new Codex task in the same project. If setup used the wrong reservation, first rerun **01-setup-peakgear-mcp.command** with the current database URL and Database Password. Restarting MCP does not replace saved connection details.
- Establish the Task 2 boundary once in the new task before continuing.
- Do not choose the ALL-MCP cleanup options.

## Task 3: Ask the raw-data question

1. In the same Codex task, ask this exact question:

    ~~~text
    <copy>
    Which products are customers interested in right now?
    </copy>
    ~~~

2. Check that Codex explains why the raw data cannot answer the question yet. LAB\_DIGITAL\_INTENT\_RAW\_T does not define:

    - Whether interest means events, sessions, or customers.
    - The grain of one row.
    - The period represented by “right now.”
    - A product name to display to a business user.


3. Do not repair the answer with a hand-written SQL ranking. A confident top-five list at this stage is the wrong outcome.

<!-- Re-capture the raw-question screenshot against the local raw tables. -->

### Checkpoint

Codex has proven its PEAKGEAR\_USER MCP session and has made a controlled stop for the raw question.

## Learn More

* [Oracle Data Studio Guide](https://docs.oracle.com/en/cloud/paas/autonomous-database/data-studio-guide/)
* [Codex project configuration and trust](https://learn.chatgpt.com/docs/config-file/config-basic)

## Acknowledgements

* **Author** - Oracle AI Lakehouse workshop team
* **Last Updated By/Date** - Teodor C. Nechita, November 2026
