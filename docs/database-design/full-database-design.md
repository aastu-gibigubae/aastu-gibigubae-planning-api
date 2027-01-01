# DATABASE DESIGN DOCUMENT
## AASTU Gibi Gubae Planning and Reporting System

**Organization:** AASTU Gibi Gubae, Planning Sub-department  
**Project:** Planning and Reporting System  
**Document type:** Database Design Specification  
**Version:** 1.0  
**Date:** December 28, 2026  
**Reference:** Software Requirements Specification (SRS), Version 0.1, December 12, 2026

---

# 1. Introduction

## 1.1 Purpose

This document describes the proposed database design for the AASTU Gibi Gubae Planning and Reporting System.

Its purpose is to explain:

- The information the system needs to store.
- The entities (tables) that represent that information.
- The relationships between those entities.
- The responsibilities of each table and its important attributes.
- The reasons behind the selected database structure.
- The integrity, security, consistency, and maintainability principles guiding the design.

This document focuses on the logical and relational design of the database. It does not describe the implementation of database models, API endpoints, SQL statements, migrations, or application code.

## 1.2 System Overview

The system replaces the existing process of preparing departmental plans and reports using shared Google Docs with a centralized, structured planning and reporting platform.

It supports ten departments and the Gibi Gubae Secretariat office, treated as the eleventh organizational unit.

The system manages:

- Weekly plans and their corresponding progress reports.
- Quarterly plans and reports.
- Half-year plans and reports.
- Annual plans and reports.
- Executive committee information and annual budgets.
- User identities and access permissions.
- Administrative responsibilities and approval workflows.
- Task carry-over between weekly plans.
- Deletion reasons, editing history, and activity records.

The database is designed to preserve historical information, support structured reporting, enforce organizational access rules, and maintain a reliable record of changes.

## 1.3 Design Objectives

The database design follows these primary objectives:

1. **Data integrity:** Prevent invalid relationships, inconsistent records, and contradictory business data.
2. **Data consistency:** Represent the same concepts uniformly across all organizational units.
3. **Traceability:** Preserve information about who created, modified, approved, or deleted records.
4. **Security:** Support explicit, unit-specific access permissions enforced by the backend.
5. **Historical preservation:** Retain past plans, reports, and their associated history.
6. **Maintainability:** Keep entities focused on their responsibilities and avoid unnecessary duplication.
7. **Extensibility:** Allow future requirements, such as additional report fields or administrative positions, without requiring fundamental redesign.
8. **Practicality:** Keep the database architecture appropriate for a relatively small application with an expected user population in the tens.

---

# 2. Database Design Approach

## 2.1 Relational Database Model

The system will use a relational database.

A relational model is appropriate because the system contains well-defined entities and relationships. For example:

- One organizational unit owns many plans.
- One plan contains multiple plan items.
- One user may have permissions for multiple organizational units.
- One report contains multiple report items.
- One plan or report may have multiple approval and revision records.

These relationships are naturally represented using primary keys, foreign keys, unique constraints, and other relational database constraints.

A relational database also provides transactional guarantees, which are important when performing operations such as approving a plan, updating permissions, or recording an audit event.

## 2.2 Normalization

The database design follows the principles of relational normalization, particularly the objectives of Third Normal Form (3NF).

The main principles are:

- Store each independent entity in its own table.
- Avoid storing multiple unrelated values in one column.
- Avoid repeating the same information unnecessarily.
- Represent one-to-many relationships using foreign keys.
- Use junction tables when a relationship requires additional attributes.
- Store information where it logically belongs.

For example, user permissions are stored in a separate `user_permissions` table rather than as a JSON object inside the user record.

Similarly, plan activities are stored in `plan_items`, not as a large collection of embedded values inside a plan record.

This structure makes the information easier to query, validate, update, and maintain.

## 2.3 Primary Keys and Foreign Keys

Each main entity will have a unique internal identifier, preferably a UUID.

Primary keys provide stable identification independently of names, organizational labels, or external identifiers.

Foreign keys establish relationships between entities and help prevent orphaned records.

For example:

- `plans.unit_id` references `organizational_units.id`.
- `plan_items.plan_id` references `plans.id`.
- `user_permissions.user_id` references `users.id`.

The design will use appropriate uniqueness and referential integrity constraints to protect these relationships.

## 2.4 Separation of Responsibilities

The design separates different categories of information:

- Identity and organizational access.
- Planning information.
- Reporting information.
- Approval information.
- Audit and historical information.

This separation avoids creating a single oversized table containing unrelated data and makes the responsibilities of individual entities clear.

---

# 3. Overview of the Database Entities

The proposed database consists of fourteen principal tables.

| No. | Table | Responsibility |
|---:|---|---|
| 1 | `users` | Stores locally recognized user identities and profile information. |
| 2 | `organizational_units` | Stores the eleven departments and Secretariat office. |
| 3 | `user_permissions` | Stores user access rights for individual organizational units. |
| 4 | `user_sessions` | Stores application authentication sessions. |
| 5 | `admin_assignments` | Stores administrator assignments derived from university organizational information. |
| 6 | `plans` | Stores weekly, quarterly, half-year, and annual plans. |
| 7 | `plan_items` | Stores activities belonging to plans. |
| 8 | `executive_committees` | Stores executive committee information. |
| 9 | `reports` | Stores quarterly, half-year, and annual report records. |
| 10 | `report_items` | Stores individual activities and measurements within reports. |
| 11 | `approval_history` | Preserves plan and report submission and approval events. |
| 12 | `activity_logs` | Records actions performed by users. |
| 13 | `deletion_records` | Stores reasons and details for soft-deletion operations. |
| 14 | `record_revisions` | Preserves historical versions of edited records. |

The tables are grouped into the following logical areas:

1. Identity and access management.
2. Planning and task management.
3. Reporting and evaluation.
4. Approval and administrative workflows.
5. Audit and historical preservation.

---

# 4. Identity and Access Management

## 4.1 Users

**Table:** `users`

### Purpose

Stores the local user identity and the profile information required by the application.

The system uses the university Single Sign-On (SSO) service for registration and authentication. Therefore, the application does not maintain an independent user-registration process.

When a user signs in, the backend communicates with SSO, validates the returned identity information, and creates or updates the corresponding local user record.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `sso_user_id` | Stable identifier of the user in the university SSO system. |
| `full_name` | User's full name. |
| `phone_number` | User's phone number, when available. |
| `department_name` | Department information obtained from SSO. |
| `sub_department_name` | Sub-department information obtained from SSO. |
| `last_sign_in_at` | Date and time of the user's latest successful sign-in. |
| `is_active` | Indicates whether the local account is active. |
| `created_at` | Date and time the local user record was created. |
| `updated_at` | Date and time the local user record was last updated. |

### Design decisions and rationale

**1. Separate local identity from SSO identity**

The application will use its own internal UUID as the primary key while retaining `sso_user_id` as a unique external identifier.

This is important because the university SSO system owns the external identity, while the application owns its local records, permissions, sessions, and business data.

If a user's name or phone number changes, the internal identity remains stable.

**2. Do not duplicate authentication credentials**

The application will not store users' SSO passwords.

The SSO service remains responsible for validating credentials. The local database stores only the identity information needed by the application.

**3. Do not store a fixed administrator role directly in the user record**

The original SRS describes three administrative positions within the Planning Sub-department.

However, the exact SSO sub-department identifier and position titles have not yet been confirmed.

Rather than hardcoding assumptions into a fixed role field, administrator assignments will be represented separately through `admin_assignments`.

This allows the application to recognize administrators using configurable organizational mappings.

**4. Separate organizational affiliation from application permissions**

A user's SSO department does not automatically determine which application data the user can access.

Even if a user belongs to a particular department, access to that unit's records requires an explicit permission grant.

This follows the agreed security policy and avoids granting access based only on organizational membership.

---

## 4.2 Organizational Units

**Table:** `organizational_units`

### Purpose

Represents the organizational units whose plans and reports are managed by the system.

The system contains eleven units:

- Ten Gibi Gubae departments.
- The Gibi Gubae Secretariat office.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `code` | Unique, stable identifier for the organizational unit. |
| `name` | Display name of the unit. |
| `sso_name` | Corresponding name used by the university SSO system, where applicable. |
| `is_active` | Indicates whether the unit is currently active. |
| `created_at` | Record creation timestamp. |

### Design decisions and rationale

**1. Represent organizational units as independent entities**

It would be possible to store department names directly in plans and user records.

However, doing so would introduce repeated text values and make it difficult to maintain consistent references.

A separate table ensures that all plans, reports, and permissions refer to the same organizational unit.

**2. Use stable unit identifiers**

The `code` attribute provides a stable identifier even if a department's display name changes.

This also avoids relying on names as foreign keys.

**3. Seed the initial eleven units**

The eleven units are known application entities. They should be inserted as initial reference data rather than created by ordinary users.

The exact names and SSO mappings must match the approved organizational information.

---

## 4.3 User Permissions

**Table:** `user_permissions`

### Purpose

Stores the permissions granted to users for individual organizational units.

The SRS requires administrators to grant either:

- Read permission.
- Read and write permission.

Users have no access by default.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `user_id` | References the user receiving the permission. |
| `unit_id` | References the organizational unit to which the permission applies. |
| `access_level` | Permission level: `READ` or `WRITE`. |
| `can_manage_permissions` | Indicates whether the user may manage permissions for this unit. |
| `granted_by` | References the user who granted the permission. |
| `created_at` | Permission creation timestamp. |
| `updated_at` | Last modification timestamp. |

### Relationships

- One user may have multiple permission records.
- One organizational unit may have multiple permission records.
- Each permission record belongs to exactly one user and one organizational unit.

A unique constraint on `(user_id, unit_id)` ensures that a user has at most one current permission record for a particular unit.

### Design decisions and rationale

**1. Use a separate permission table instead of a JSON field**

The SRS describes permissions conceptually as a mapping between departments and rights.

A JSON representation could store that information, but a relational permission table provides stronger integrity and easier querying.

For example, the system can efficiently answer:

- Which users can access a particular unit?
- Which units can a particular user access?
- Which users have write permission?
- Who granted a particular permission?

**2. Store the highest applicable access level**

The design uses `READ` and `WRITE`.

`WRITE` includes the ability to read and perform permitted modifications. It therefore represents read-and-write access without requiring a separate read permission record.

**3. Support delegated permission management**

Management has indicated that administrators may delegate permission-granting responsibilities to plan owners.

The `can_manage_permissions` attribute supports this requirement.

A delegated permission manager must only be able to manage permissions for the organizational unit where that delegation applies.

They must not be able to grant administrative privileges or manage permissions outside their authorized scope.

**4. Enforce authorization on the backend**

The database stores the permissions, but the backend must check them on every protected request.

Hiding frontend controls is not sufficient authorization.

**5. Keep administrative privileges separate**

An administrator has application-wide administrative authority, while ordinary permissions are unit-specific.

These are separate concepts and should not be mixed into one access-level field.

---

## 4.4 User Sessions

**Table:** `user_sessions`

### Purpose

Stores authenticated application sessions after successful SSO authentication.

Although SSO authenticates the user, the application still needs its own mechanism for identifying and validating requests to its API.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `user_id` | References the authenticated user. |
| `token_hash` | Secure hash of the application's opaque session token. |
| `expires_at` | Session expiration timestamp. |
| `revoked_at` | Timestamp when the session was revoked, if applicable. |
| `last_used_at` | Timestamp of the latest recorded session use. |
| `created_at` | Session creation timestamp. |

### Design decisions and rationale

**1. Use application-managed sessions rather than treating the SSO token as the application session**

The application and SSO service have different responsibilities.

SSO verifies identity. The application manages its own access rules and session lifecycle.

We therefore propose an opaque, randomly generated application session token, with only its hash stored in the database.

**2. Support revocation**

A session can be revoked independently of its expiration time.

This is useful when a user signs out, an account is disabled, or a security incident occurs.

**3. Keep session data separate from user profile data**

A user may have multiple sessions, such as separate browser sessions or devices.

A separate table supports this naturally.

**4. Protect browser sessions**

The intended browser session should be delivered through an appropriately configured secure, HttpOnly, SameSite cookie, with suitable CSRF protection for cookie-authenticated state-changing requests.

Sessions are fixed at 24 hours from sign-in (`expires_at` is not extended on use).

---

## 4.5 Administrator Assignments

**Table:** `admin_assignments`

### Purpose

Represents users who currently hold administrator privileges in the application.

Administrator status is derived from organizational information returned by SSO, but the application maintains its own authorization state.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `user_id` | References the administrator. |
| `sso_sub_department_id` | Identifier of the relevant SSO sub-department, when available. |
| `sso_position` | Position identifier or title received from SSO. |
| `starts_at` | Beginning of the administrative assignment. |
| `ends_at` | End of the assignment, if applicable. |
| `is_active` | Indicates whether the assignment is currently active. |
| `synced_at` | Last time the assignment was synchronized with SSO. |
| `created_at` | Assignment creation timestamp. |
| `updated_at` | Last update timestamp. |

### Design decisions and rationale

**1. Do not hardcode unconfirmed administrative titles**

The SRS identifies the Head, Deputy, and Secretary as administrators, but the exact identifiers and titles in the SSO system remain unconfirmed.

Storing the external position information separately allows the application to map the confirmed SSO values to administrator status without redesigning the user table.

**2. Separate administrator status from ordinary unit permissions**

Administrators have broader application responsibilities, including permission management and approval.

Their privileges should not be represented as ordinary unit-level permissions.

**3. Synchronize administrative status with SSO**

When the backend synchronizes a user's organizational information, it should update the corresponding local assignment.

If a user no longer holds an eligible administrative position, their administrative privileges should be removed without deleting their ordinary unit permissions or historical records.

Authorization checks should use the current local assignment state. A synchronization or refresh mechanism is needed to discover external changes; changes in SSO cannot be reflected locally until that synchronization occurs.

---

# 5. Planning and Task Management

## 5.1 Plans

**Table:** `plans`

### Purpose

Stores the main information for all planning periods.

The system supports four plan types:

- Weekly.
- Quarterly.
- Half-year.
- Annual.

We propose storing these plan types in a shared `plans` table rather than creating a separate table for every plan type.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `unit_id` | References the organizational unit that owns the plan. |
| `plan_type` | `WEEKLY`, `QUARTERLY`, `HALF_YEAR`, or `ANNUAL`. |
| `period_year` | Business year used to organize the plan. |
| `period_number` | Period identifier where applicable, such as quarter 1–4 or half-year 1–2. |
| `start_date` | Beginning of the plan period, stored as a Gregorian date. |
| `end_date` | End of the plan period, stored as a Gregorian date. |
| `status` | Plan status: `DRAFT`, `PENDING`, or `APPROVED`. |
| `executive_committee_id` | References the responsible executive committee, where applicable. |
| `budget_amount` | Annual plan budget amount, where applicable. |
| `funding_source` | Annual plan funding source, where applicable. |
| `created_by` | References the user who created the plan. |
| `created_at` | Plan creation timestamp. |
| `updated_at` | Last update timestamp. |
| `deleted_at` | Soft-deletion timestamp, if deleted. |
| `deleted_by` | User who performed the deletion, if deleted. |

### Design decisions and rationale

**1. Use one shared plans table**

Weekly, quarterly, half-year, and annual plans share common concepts:

- Organizational ownership.
- Planning period.
- Plan type.
- Creation information.
- Status.
- Associated activities.

Separate tables for every plan type would duplicate much of this common structure.

A shared table makes it easier to search, filter, compare, and retrieve plans across different periods.

Type-specific attributes can be nullable where they are not applicable, with business rules ensuring that only valid combinations are accepted.

**2. Keep plan activities separate**

A plan may contain many activities. These activities belong in `plan_items`.

This avoids storing multiple activities in a single field and allows individual activities to be edited, carried over, evaluated, and soft-deleted independently.

**3. Store period information explicitly**

The system must support browsing by organizational unit, year, and record type.

The period fields make it possible to retrieve the correct records without depending on text descriptions.

For quarterly plans, `period_number` represents quarters 1–4.

For half-year plans, it represents periods 1–2.

For weekly plans, the actual date range is the authoritative period definition.

**4. Store Gregorian dates**

The SRS explicitly requires the frontend to accept and display Ethiopian calendar dates while converting them to Gregorian dates before sending them to the backend.

Therefore, the database stores `start_date` and `end_date` as Gregorian dates.

The business year used for browsing and reporting must also be defined consistently. Because the application uses the Ethiopian calendar, the proposed `period_year` represents the Ethiopian business year, not automatically the Gregorian year.

The exact source of that value, whether supplied by the frontend or derived by the backend, must be confirmed before implementation.

**5. Store annual budget information with the annual plan**

The SRS requires a budget amount and funding source only for annual plans.

The funding source may represent:

- Members.
- Gibi Gubae Secretariat.
- Both.

The budget fields therefore belong to the annual plan rather than to every plan item or every plan type.

**6. Enforce weekly date-range consistency**

Management clarified that one organizational unit must not have two weekly plans covering the same dates or overlapping periods.

This rule should be enforced at the database level, not only through frontend validation.

A PostgreSQL exclusion constraint over the organizational unit and weekly date range is a suitable solution. Soft-deleted weekly plans must be excluded from this conflict check.

**7. Preserve historical records**

Plans must remain available for past years.

Soft deletion is used instead of permanent deletion, and the database retains the information needed to identify deleted records and their deletion reasons.

---

## 5.2 Plan Items

**Table:** `plan_items`

### Purpose

Stores the individual activities that belong to a plan.

A plan is the container for a planning period, while a plan item represents one activity within that period.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `plan_id` | References the plan containing the item. |
| `description` | Description of the planned activity. |
| `result` | Result or outcome associated with the activity. |
| `completion_status` | Indicates whether the activity is completed or not completed, where applicable. |
| `completion_percentage` | Percentage of completion, where applicable. |
| `reason` | Explanation for incomplete work, when required. |
| `notes` | Additional progress information. |
| `carried_over_from_id` | References the previous plan item from which this item was carried over. |
| `created_at` | Item creation timestamp. |
| `updated_at` | Last update timestamp. |
| `deleted_at` | Soft-deletion timestamp, if deleted. |
| `deleted_by` | User who performed the deletion, if deleted. |

### Design decisions and rationale

**1. Separate plan headers from plan items**

A plan contains multiple activities, and each activity has its own completion information.

Separating the two allows activities to be managed independently while preserving the plan's overall identity.

**2. Store weekly progress on the plan item**

The SRS explicitly states that a weekly plan and its report form one record.

Therefore, the system does not need a separate weekly report table.

Each weekly plan item can be marked as completed or not completed and can contain notes and a reason for incomplete work.

This avoids duplicating weekly plan information into a separate report record.

**3. Support task carry-over through a self-referencing relationship**

The `carried_over_from_id` attribute references another record in the same `plan_items` table.

For example:

- A task is created in Week 1.
- It remains incomplete.
- The task is carried into Week 2.
- If it remains incomplete, it can be carried into Week 3.

Each new item points to its immediate predecessor.

This creates a traceable chain of task continuity without overwriting the original weekly record.

**4. Preserve the distinction between an original task and its carried-over version**

A carried-over task should be represented as a new plan item in the next plan, not by moving the original item from one plan to another.

This preserves historical accuracy: the original week's record remains unchanged as a historical record of what was planned and what happened.

**5. Validate carry-over relationships**

A carry-over reference must point to a valid previous item.

The backend should validate that the source item belongs to an earlier plan and that the carry-over operation is permitted.

The system should also prevent self-referencing and circular carry-over chains.

**6. Support repeated carry-over**

The design does not limit a task to one carry-over operation.

A task may continue across multiple weekly plans, preserving its lineage.

---

## 5.3 Executive Committees

**Table:** `executive_committees`

### Purpose

Stores information about the executive committee responsible for a given annual planning period.

The SRS requires an annual plan to be associated with the current executive committee.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `name` | Name or identifying label of the executive committee. |
| `start_date` | Beginning of the committee's term. |
| `end_date` | End of the committee's term, where known. |
| `created_at` | Record creation timestamp. |

### Design decisions and rationale

**1. Represent committees independently of users**

An executive committee is an organizational entity, not necessarily a single user.

It should therefore have its own table rather than being represented by a user identifier or a text value embedded in an annual plan.

**2. Allow committee reuse**

One executive committee may be associated with multiple annual plans across different organizational units.

A separate table avoids repeating the committee's name and term information in every annual plan.

**3. Do not introduce committee membership without a requirement**

The current requirements only require identifying the committee responsible for an annual plan.

A separate committee-membership table may be introduced if management later requires tracking individual committee members.

---

# 6. Reporting and Evaluation

## 6.1 Reports

**Table:** `reports`

### Purpose

Stores the main information for quarterly, half-year, and annual reports.

Weekly progress is stored directly in weekly plans and their plan items, so it does not require a separate weekly report record.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `unit_id` | References the organizational unit submitting the report. |
| `report_type` | `QUARTERLY`, `HALF_YEAR`, or `ANNUAL`. |
| `period_year` | Business year associated with the report. |
| `period_number` | Quarter or half-year identifier, where applicable. |
| `status` | Report status: `DRAFT`, `PENDING`, or `APPROVED`. |
| `created_by` | References the user who created the report. |
| `created_at` | Report creation timestamp. |
| `updated_at` | Last update timestamp. |
| `deleted_at` | Soft-deletion timestamp, if deleted. |
| `deleted_by` | User who performed the deletion, if deleted. |

### Design decisions and rationale

**1. Separate reports from plans**

Plans describe intended activities, while reports describe actual performance.

Although the two are related, they have different responsibilities and lifecycles.

A separate `reports` table prevents planning information and evaluation information from becoming mixed in one entity.

**2. Use a shared report table**

Quarterly, half-year, and annual reports share common concepts such as organizational ownership, reporting period, status, and creator.

A shared table avoids duplicating the same structure across multiple report types.

**3. Store report activities separately**

Individual activities, completion percentages, reasons, and measurement information belong in `report_items`.

**4. Keep report creation manual in the initial design**

The SRS anticipates that the application may eventually help summarize information already available in weekly records.

However, the exact summarization rules depend on report formats that management must supply.

We therefore keep reports as explicit records entered and reviewed through the application.

Automatic report generation or calculation should not be assumed until those rules are approved.

**5. Support an approval lifecycle**

The agreed initial report workflow is:

`DRAFT → PENDING → APPROVED`

A report is prepared, submitted for review, and approved by an administrator.

More advanced rejection or rework stages should only be introduced when their requirements are confirmed.

---

## 6.2 Report Items

**Table:** `report_items`

### Purpose

Stores individual activities, results, and evaluation information contained in a report.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `report_id` | References the report containing the item. |
| `description` | Description of the activity or reported work. |
| `completion_status` | Completion status of the reported activity. |
| `completion_percentage` | Percentage of completion. |
| `reason` | Explanation for incomplete or partially completed work. |
| `measurement_method` | Method used to measure or calculate the reported result. |
| `notes` | Additional information about the activity. |
| `is_out_of_plan` | Indicates whether the work was performed outside the original plan, if applicable. |
| `created_at` | Item creation timestamp. |
| `updated_at` | Last update timestamp. |
| `deleted_at` | Soft-deletion timestamp, if deleted. |
| `deleted_by` | User who performed the deletion, if deleted. |

### Design decisions and rationale

**1. Separate report-level information from individual report activities**

A report may contain many activities.

Storing each activity separately allows the system to evaluate individual tasks, preserve their completion information, and support structured reporting.

**2. Store completion percentages as numeric values**

Completion percentages should use a decimal numeric type rather than floating-point storage.

A database constraint should ensure that values are within the valid range of 0 to 100.

The exact calculation and rounding rules must be confirmed by management.

**3. Store measurement methods explicitly**

The SRS requires a separate section explaining the percentage of work not completed and how that percentage was measured.

A `measurement_method` attribute allows the system to preserve the explanation behind a reported measurement rather than storing only a percentage.

**4. Allow for work outside the original plan**

Management clarified that report templates may include activities performed outside the original plan.

The `is_out_of_plan` attribute provides a way to distinguish such work.

The final report structure may require additional fields once the official templates are supplied.

**5. Keep the schema adaptable to report templates**

The exact fields for indicators, measurements, planned-but-uncompleted activities, exceptions, and other report sections are not fully finalized.

The current structure captures the shared concepts without pretending that all report templates are already known.

Additional normalized fields or related tables can be introduced after management provides the final formats.

---

# 7. Approval and Administrative Workflows

## 7.1 Approval History

**Table:** `approval_history`

### Purpose

Stores the history of submissions and approval decisions for plans and reports.

The SRS requires quarterly, half-year, and annual plans to be approved by administrators. The agreed initial workflow also applies an approval process to the corresponding non-weekly reports.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `record_type` | Identifies whether the target is a plan or report. |
| `record_id` | Identifies the specific plan or report. |
| `reviewer_id` | References the user who performed the submission or review action. |
| `action` | Action performed, such as `SUBMITTED` or `APPROVED`. |
| `reason` | Optional explanation associated with the action. |
| `created_at` | Timestamp of the event. |

### Design decisions and rationale

**1. Preserve approval events separately from the current record status**

The `status` attribute in a plan or report represents its current state.

It does not provide a complete history of how the record reached that state.

The approval history table preserves those events.

**2. Keep multiple approval records**

A record may be submitted and reviewed more than once in its lifetime if future workflow requirements introduce revision and resubmission.

Instead of overwriting a previous approval event, the system preserves each event as a separate record.

This makes the review process traceable.

**3. Use a shared approval history table**

Both plans and reports require approval-related events.

A shared table avoids duplicating the same event structure.

The `record_type` and `record_id` pair identifies the target record.

This is a polymorphic relationship: the database cannot enforce a conventional foreign key from `record_id` to two different tables.

Consequently, the backend must validate that the target exists and that its type is valid before creating an approval event.

**4. Keep workflow actions controlled**

The client must not be allowed to set arbitrary approval statuses.

Submission and approval should be handled through explicit business operations that validate the current status, the user's authority, and the allowed transition.

The initial supported lifecycle is:

`DRAFT → PENDING → APPROVED`

A rejection state is not included in the initial design because it has not yet been confirmed as a required workflow stage.

---

# 8. Audit and Historical Preservation

## 8.1 Activity Logs

**Table:** `activity_logs`

### Purpose

Records actions performed by users throughout the application.

The SRS explicitly requires every action other than viewing to be recorded.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `user_id` | References the user who performed the action. |
| `action` | Type of action performed. |
| `record_type` | Type of affected record. |
| `record_id` | Identifier of the affected record. |
| `unit_id` | Organizational unit associated with the action, where applicable. |
| `created_at` | Timestamp of the action. |

### Examples of recorded actions

- Creating a plan.
- Updating a plan.
- Creating or updating a plan item.
- Submitting a plan or report.
- Approving a plan or report.
- Deleting a record.
- Granting or changing permissions.
- Removing permissions.
- Assigning or removing administrator privileges.

### Design decisions and rationale

**1. Use a centralized activity log**

Instead of creating separate audit tables for every type of action, the system uses one table to record application-wide activity.

This makes it easier to display and filter activity across the application.

**2. Record who, what, where, and when**

The activity log preserves the information needed to answer:

- Who performed the action?
- What action was performed?
- Which record was affected?
- Which organizational unit was involved?
- When did it happen?

**3. Do not store complete record contents in the activity log**

The SRS explicitly states that activity logs should not contain the full content of changes.

Large text fields and other record contents would make the log unnecessarily large and difficult to manage.

Detailed edit history is handled separately through `record_revisions`.

**4. Make audit logging transactional**

A business operation and its corresponding activity log entry should be committed as part of the same database transaction.

For example, if an update succeeds but the audit record fails, the entire operation should be rolled back.

This prevents successful changes from being stored without their required audit events.

---

## 8.2 Deletion Records

**Table:** `deletion_records`

### Purpose

Stores the reason and details associated with the deletion of a record.

The SRS requires users to provide a reason when deleting or cancelling plans and items.

Management further clarified that permanent deletion is not permitted.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `record_type` | Type of deleted record. |
| `record_id` | Identifier of the deleted record. |
| `deleted_by` | References the user who performed the deletion. |
| `reason` | Explanation for the deletion. |
| `created_at` | Timestamp of the deletion event. |

### Design decisions and rationale

**1. Use soft deletion instead of permanent deletion**

A record should not be physically removed from the database merely because a user chooses to delete it.

Instead, the target record is marked as deleted using attributes such as `deleted_at` and `deleted_by`.

This preserves historical information and prevents accidental loss of important organizational records.

**2. Keep deletion reasons in a dedicated table**

The target record contains its deletion state, while `deletion_records` preserves the reason and details of the deletion event.

This separates the current state of a record from its deletion history.

**3. Require a reason**

The system should require a meaningful deletion reason.

A predefined option such as "Entered by mistake" may be provided to make the process convenient.

**4. Preserve deleted records for audit and history**

Deleted records should be excluded from ordinary active-record queries but remain available to authorized administrative or historical views.

**5. Apply deletion rules according to record status and period**

The agreed rules are:

- Ordinary users may delete permitted records only within their authorization and the applicable workflow restrictions.
- Approved records cannot be edited or deleted by ordinary users.
- Records belonging to ended periods cannot be modified by ordinary users.
- Administrators may make permitted corrections or soft-delete records, but must provide reasons where required.
- Permanent deletion is not allowed.

---

## 8.3 Record Revisions

**Table:** `record_revisions`

### Purpose

Preserves the historical versions of records that have been edited.

The activity log identifies that a record was updated, but it does not preserve the actual content of the previous version.

Record revisions address this limitation.

### Proposed attributes

| Attribute | Description |
|---|---|
| `id` | Internal UUID primary key. |
| `record_type` | Type of edited record. |
| `record_id` | Identifier of the edited record. |
| `revision_number` | Sequential revision number for the record. |
| `edited_by` | References the user who performed the edit. |
| `edit_reason` | Explanation for the edit, when required. |
| `snapshot` | JSONB representation of the record version. |
| `created_at` | Timestamp when the revision was recorded. |

### Design decisions and rationale

**1. Separate revision history from activity logging**

These two tables solve different problems.

`activity_logs` answers:

"What action happened?"

`record_revisions` answers:

"What did the record look like after that edit?"

Keeping these responsibilities separate avoids making the activity log unnecessarily large.

**2. Preserve snapshots of edited records**

The `snapshot` attribute stores a structured representation of the record at a particular revision.

This allows the application to inspect previous versions without requiring every field to be duplicated as a separate column in the revision table.

**3. Use JSONB for revision snapshots**

PostgreSQL JSONB is appropriate for historical snapshots because different record types may have different attributes.

It provides flexibility while preserving the structured representation of the record.

The main business data remains in normalized relational tables; JSONB is used specifically for historical snapshots rather than as a replacement for the relational model.

**4. Require reasons for sensitive administrative edits**

Administrators may need to correct approved records or records belonging to ended periods.

Such edits must include a reason so that the correction is explainable and traceable.

**5. Support an edited indicator**

The application can determine whether a record has ever been edited by checking whether it has revision history.

This allows the interface to display an "Edited" indicator.

A more advanced feature showing whether a record changed since a particular user last viewed it would require additional read-tracking information. That feature is not included in the current schema.

**6. Validate polymorphic references**

Like `activity_logs` and `deletion_records`, the combination of `record_type` and `record_id` does not create a conventional foreign key to every possible target table.

The backend must validate the target record and ensure that revision history is associated with a valid record.

---

# 9. Entity Relationships

The following relationships describe the proposed logical database structure.

## 9.1 Identity and Access Relationships

- One `user` can have many `user_sessions`.
- One `user` can have many `user_permissions`.
- One `organizational_unit` can have many `user_permissions`.
- One `user` can have many `admin_assignments`.
- One user may grant permissions to other users.

## 9.2 Planning Relationships

- One `organizational_unit` can have many `plans`.
- One `plan` can contain many `plan_items`.
- One `executive_committee` can be associated with many annual plans.
- One `plan_item` can be the source of multiple carried-over items.
- Each carried-over `plan_item` references at most one immediate predecessor.

## 9.3 Reporting Relationships

- One `organizational_unit` can have many `reports`.
- One `report` can contain many `report_items`.

## 9.4 Approval and Audit Relationships

- One user can perform many approval actions.
- One plan or report can have many approval history entries.
- One user can create many activity log entries.
- One user can create many deletion records.
- One user can create many record revisions.
- A plan, plan item, report, or report item can have multiple revision or deletion history entries where applicable.

## 9.5 Textual Entity Relationship Diagram

```text
USERS
 ├── 1:N ── USER_SESSIONS
 ├── 1:N ── USER_PERMISSIONS ── N:1 ── ORGANIZATIONAL_UNITS
 ├── 1:N ── ADMIN_ASSIGNMENTS
 ├── 1:N ── PLANS (created_by)
 ├── 1:N ── REPORTS (created_by)
 ├── 1:N ── APPROVAL_HISTORY (reviewer_id)
 ├── 1:N ── ACTIVITY_LOGS
 ├── 1:N ── DELETION_RECORDS
 └── 1:N ── RECORD_REVISIONS (edited_by)

ORGANIZATIONAL_UNITS
 ├── 1:N ── USER_PERMISSIONS
 ├── 1:N ── PLANS
 └── 1:N ── REPORTS

EXECUTIVE_COMMITTEES
 └── 1:N ── PLANS

PLANS
 ├── 1:N ── PLAN_ITEMS
 └── 1:N ── APPROVAL_HISTORY

PLAN_ITEMS
 └── 1:N ── PLAN_ITEMS
             (self-reference: carry-over lineage)

REPORTS
 ├── 1:N ── REPORT_ITEMS
 └── 1:N ── APPROVAL_HISTORY

PLANS / PLAN_ITEMS / REPORTS / REPORT_ITEMS
 ├── 1:N ── RECORD_REVISIONS
 └── 1:N ── DELETION_RECORDS
```

**Note:** The audit, deletion, revision, and approval tables use polymorphic record references where a single table needs to refer to multiple record types. These references require application-level validation because they cannot be represented by one ordinary foreign key to several target tables.

---

# 10. Important Database Constraints and Business Rules

The database should enforce as many integrity rules as reasonably possible.

Application validation remains necessary for rules that depend on workflow, user authority, or multiple related records.

## 10.1 Identity and Permission Constraints

- `users.sso_user_id` must be unique.
- Each organizational unit must have a unique code.
- A user must not have duplicate permission records for the same unit.
- Every permission must reference an existing user and organizational unit.
- Access levels must be restricted to the supported values.
- Delegated permission managers must not be able to grant administrator privileges.

## 10.2 Planning Constraints

- Every plan must belong to an existing organizational unit.
- Every plan must have a valid plan type.
- Every plan must have a valid period.
- A plan's end date must not precede its start date.
- Annual budget fields must only be used for annual plans.
- A quarterly plan's period number must be between 1 and 4.
- A half-year plan's period number must be between 1 and 2.
- A weekly plan must have a valid date range.
- Weekly plans belonging to the same unit must not overlap.
- Soft-deleted weekly plans should not prevent the creation of a replacement plan.
- Plan items must belong to valid plans.
- Carry-over references must not point to the item itself or create circular references.

## 10.3 Reporting Constraints

- Every report must belong to an existing organizational unit.
- Report types must be restricted to the supported types.
- Report period information must be valid.
- Report items must belong to valid reports.
- Completion percentages must be within 0–100.
- Completion reasons must be supplied where the applicable business rules require them.
- Measurement information must be retained for the required report sections.

## 10.4 Approval Constraints

- Only authorized administrators may approve records.
- A record must be in a valid state before an approval action is accepted.
- Approval status must not be changed arbitrarily by the frontend.
- Approval events must be preserved in `approval_history`.
- Approved records must be protected from ordinary-user modifications.

## 10.5 Deletion and Historical Constraints

- Deletion requires a reason.
- Business records must not be permanently deleted.
- Soft-deleted records must be excluded from ordinary active-record queries.
- Deletion events must be preserved.
- Every meaningful edit must produce a revision record.
- Administrative corrections to protected records must include an explanation.
- Audit records should not be silently removed or modified through ordinary application operations.

---

# 11. Data Types and Database-Level Practices

The following database practices are recommended for the design.

## 11.1 UUID Identifiers

Use UUID primary keys for the main entities.

**Reason:** UUIDs provide stable identifiers that are independent of sequential numbering and external identity systems.

They also make it easier to reference records across different parts of the application without exposing predictable record numbers.

## 11.2 Date and Timestamp Types

Use:

- `DATE` for planning period boundaries.
- Timezone-aware timestamps for creation, modification, approval, deletion, and session events.

**Reason:** A planning period is a calendar date range, while audit and authentication events represent precise points in time.

The distinction prevents unnecessary time-of-day information from being attached to date-only business concepts.

## 11.3 Numeric Types for Financial and Percentage Values

Use an appropriate fixed-precision decimal type for budget amounts and completion percentages.

**Reason:** Floating-point arithmetic can introduce precision errors, which are undesirable for financial values and percentage reporting.

## 11.4 Enumerated Values and Check Constraints

Use controlled values for attributes such as:

- Plan type.
- Report type.
- Approval status.
- Access level.
- Completion status.
- Audit action.

The database should reject unsupported values.

Where practical, the design should use database constraints to protect important invariants rather than relying entirely on frontend validation.

## 11.5 Unique Constraints

Use unique constraints for values that must not be duplicated, including:

- SSO user identifiers.
- Organizational unit codes.
- User and unit permission combinations.

These constraints protect the database even when multiple requests attempt to create conflicting records concurrently.

## 11.6 Indexing

Indexes should be created for columns frequently used in filtering, joining, and authorization checks.

Likely candidates include:

- `users.sso_user_id`.
- `organizational_units.code`.
- `user_permissions.user_id`.
- `user_permissions.unit_id`.
- `plans.unit_id`.
- `plans.plan_type`.
- `plans.period_year`.
- `plans.status`.
- `reports.unit_id`.
- `reports.report_type`.
- `reports.period_year`.
- `approval_history.record_type` and `approval_history.record_id`.
- `activity_logs.user_id`.
- `activity_logs.unit_id`.
- `activity_logs.created_at`.
- `record_revisions.record_type` and `record_revisions.record_id`.

Indexes should be based on actual query patterns and verified with database query plans. Creating indexes on every column is not recommended because indexes also consume storage and increase the cost of writes.

## 11.7 Transaction Management

Operations involving multiple related changes must be performed transactionally.

Examples include:

- Updating a plan and recording its revision.
- Deleting a plan and recording its deletion reason.
- Approving a report and recording its approval event.
- Changing permissions and recording the corresponding activity.

The operation and its required history records must either succeed together or fail together.

## 11.8 Soft Deletion

Business records use soft deletion.

A soft-deleted record remains in the database but is marked as deleted.

This supports historical preservation and makes accidental data loss less likely.

Ordinary queries must consistently exclude soft-deleted records unless the user is authorized to view them.

## 11.9 Data Retention

Historical records must remain available across years.

The database must not automatically remove old plans, reports, or associated history simply because their periods have ended.

This follows the SRS requirement that past-year data remain available and protected from ordinary-user modification.

---

# 12. Security and Data Integrity Considerations

## 12.1 Backend-Enforced Authorization

The backend must enforce access permissions for every protected operation.

The database provides the information needed to make authorization decisions, but the application must evaluate those permissions before returning or modifying business data.

A user without permission must not be able to retrieve records merely by guessing an identifier or calling an API endpoint directly.

## 12.2 Principle of Least Privilege

Users should receive only the permissions required for their responsibilities.

The default state is no access.

Read-only access should be granted when modification is unnecessary, while write access should be reserved for users responsible for maintaining records.

Delegated permission management must be limited to the relevant organizational unit.

## 12.3 Separation of Authentication and Authorization

Authentication answers:

"Who is the user?"

Authorization answers:

"What is this user allowed to do?"

SSO handles identity verification. The application manages local sessions, administrator assignments, and unit-level permissions.

Keeping these responsibilities separate allows application authorization rules to remain under the application's control.

## 12.4 Sensitive Information

The database should not store SSO passwords.

Application session tokens should not be stored in plaintext.

Secrets and database credentials must be maintained through environment configuration rather than committed to source control.

## 12.5 Referential Integrity

Foreign keys should protect relationships between users, units, plans, reports, and their child records.

Deletion policies should preserve historical and audit information.

Hard deletion of users or organizational units should not be allowed where it would break historical references.

---

# 13. Decisions That Are Still Pending Confirmation

The current design is sufficiently defined to begin implementation of the foundational entities. However, several details must be finalized before the corresponding areas are fully implemented.

| Area | Pending decision | Why it matters |
|---|---|---|
| Administrator identification | Exact SSO Planning Sub-department identifier and the three eligible position titles. | Determines how administrator assignments are created and synchronized. |
| SSO synchronization | How the application learns about administrative changes during an active session. | Determines how quickly revoked administrative privileges take effect. |
| Ethiopian business year | Whether the frontend supplies the Ethiopian year or the backend derives it. | Ensures consistent year-based browsing and reporting. |
| Report templates | Final quarterly, half-year, and annual report formats. | Determines the final fields and relationships in report items. |
| Report measurements | Exact percentage calculations, rounding, and measurement methods. | Prevents inconsistent evaluation results. |
| Report indicators | Required indicator and measurement fields for each report type. | Determines whether additional structured entities are necessary. |
| Report workflow | Whether administrators need rejection or rework stages. | Determines whether additional approval actions and statuses are required. |
| Edit-history visibility | Whether detailed revision history is visible only to administrators or also to ordinary authorized users. | Determines access rules for revision records. |
| Read tracking | Whether users must see changes made since their last visit. | Would require additional per-user record-view tracking. |
| Executive committee details | Whether individual committee members must be recorded. | Determines whether a committee-membership table is needed. |
| SSO user lookup | Exact behavior and authorization requirements of the SSO user-search endpoint. | Affects user discovery and permission administration. |

These pending items should be resolved through confirmation from management or the SSO provider rather than being implemented through assumptions.

---

# 14. Design Decisions and Their Benefits

The following table summarizes the most important architectural decisions.

| Design decision | Reason | Main benefit |
|---|---|---|
| Relational database | Data has clear entities and relationships. | Strong integrity and structured queries. |
| Separate users and permissions | Identity and access are different concerns. | Flexible authorization. |
| Separate application sessions | SSO identity and local application access have different lifecycles. | Revocable and independently managed sessions. |
| Separate administrator assignments | Administrative positions originate from external organizational data. | Configurable and maintainable administration. |
| Shared plans table | Plan types share common attributes. | Less duplication and easier browsing. |
| Separate plan items | A plan contains multiple independently managed activities. | Better task management and carry-over. |
| Self-referencing carry-over | Tasks may continue across multiple weekly periods. | Preserved task lineage. |
| Shared reports table | Non-weekly reports share common metadata. | Consistent reporting structure. |
| Separate report items | Reports contain multiple evaluated activities. | Structured performance data. |
| Separate approval history | Current status alone cannot preserve approval events. | Traceable approval lifecycle. |
| Soft deletion | Permanent deletion is prohibited. | Historical preservation. |
| Separate deletion records | Deletion reasons must be retained. | Accountability. |
| Separate record revisions | Activity logs do not preserve old record contents. | Historical edit tracking. |
| Central activity log | All non-viewing actions must be recorded. | Application-wide auditability. |
| Gregorian date storage | Required by the SRS. | Consistent date representation and comparison. |
| Database constraints | Important rules must hold even under concurrent requests. | Stronger data integrity. |

---

# 15. Conclusion

The proposed database design provides a structured foundation for the AASTU Gibi Gubae Planning and Reporting System.

It organizes the system around clearly defined entities for users, organizational units, permissions, plans, activities, reports, approvals, and historical records.

The design deliberately separates concepts that have different responsibilities while maintaining explicit relationships between them.

The most important characteristics of the proposed design are:

- A centralized relational structure for all eleven organizational units.
- Explicit user permissions and application-managed administrative assignments.
- A shared planning model that supports all four planning periods.
- Task-level weekly progress tracking and traceable carry-over.
- Separate reporting entities for non-weekly performance evaluation.
- Controlled approval workflows with preserved approval history.
- Soft deletion and mandatory deletion reasons.
- Revision snapshots and centralized activity logging.
- Database constraints that protect important business rules.
- Preservation of historical records across planning years.

The design also avoids introducing unnecessary infrastructure or complexity. It is intended to be maintainable by a small development team while remaining sufficiently structured to support future requirements.

**The database design is the foundation for the application's data integrity, authorization, reporting, and historical accountability. Its implementation should follow the relationships and business rules documented here, while pending decisions should be resolved before the affected features are finalized.**

---

# References

1. AASTU Gibi Gubae, Planning Sub-department. *Software Requirements Specification: Planning and Reporting System*, Version 0.1, December 12, 2026.
2. Relational database design principles, including normalization, primary and foreign key constraints, referential integrity, and transactional consistency.
3. PostgreSQL database design capabilities, including UUID identifiers, JSONB, check constraints, unique constraints, indexes, transactions, and exclusion constraints.
