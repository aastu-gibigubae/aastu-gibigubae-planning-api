# DATABASE DESIGN OVERVIEW
## AASTU Gibi Gubae Planning and Reporting System

**Prepared for:** AASTU Gibi Gubae Management  
**Prepared by:** Software Development Team  
**Date:** December 28, 2026  
**Document Type:** Executive Database Design Summary

---

## 1. Introduction

This document presents the proposed database design for the AASTU Gibi Gubae Planning and Reporting System. The system is intended to centralize the preparation, management, approval, and evaluation of plans and reports across the ten departments and the Gibi Gubae Secretariat office.

The database is designed to provide a reliable and structured foundation for managing organizational activities, tracking progress, preserving historical records, and enforcing appropriate access permissions.

The design follows relational database principles, prioritizing data integrity, security, consistency, maintainability, and future extensibility.

## 2. Overview of the Proposed Database

The proposed database consists of fourteen main tables, organized into five functional areas.

| Functional area | Main tables | Purpose |
|---|---|---|
| User and access management | `users`, `organizational_units`, `user_permissions`, `user_sessions`, `admin_assignments` | Manage user identities, authentication sessions, organizational units, and access rights. |
| Planning management | `plans`, `plan_items`, `executive_committees` | Manage weekly, quarterly, half-year, and annual plans, including activities, budgets, and committee information. |
| Reporting and evaluation | `reports`, `report_items` | Store periodic reports, activities, completion percentages, and measurement information. |
| Approval management | `approval_history` | Preserve plan and report submission and approval events. |
| Audit and historical records | `activity_logs`, `deletion_records`, `record_revisions` | Track user actions, deletion reasons, and previous versions of edited records. |

This structure separates information according to its responsibility while maintaining clear relationships between the different parts of the system.

## 3. Important Design Decisions and Their Rationale

### 3.1 Centralized Planning Structure

Instead of creating separate database tables for weekly, quarterly, half-year, and annual plans, the design uses a shared `plans` table.

Each plan is distinguished by its type and reporting period, while its individual activities are stored in `plan_items`.

**Why this approach?**

- Reduces duplicated database structures.
- Provides consistent management across all planning periods.
- Makes searching and comparing plans easier.
- Allows activities to be managed independently.

Weekly progress is maintained directly within weekly plans because the SRS defines a weekly plan and its report as one record. This avoids unnecessary duplication.

### 3.2 Separate Reporting Structure

Quarterly, half-year, and annual reports are stored separately from plans through the `reports` and `report_items` tables.

Plans describe intended activities, whereas reports describe actual performance and results.

This separation supports independent reporting, evaluation, and approval while allowing the system to compare reported performance against planned activities.

### 3.3 Task Carry-Over and Historical Continuity

Uncompleted weekly activities can be carried into subsequent weekly plans.

The database uses a self-referencing relationship between plan items to preserve the connection between an original activity and its carried-over versions.

This ensures that previous weekly records remain intact and that the progress of an activity can be traced across multiple weeks.

### 3.4 Explicit User Permissions

The system uses the university's Single Sign-On (SSO) service to authenticate users. However, application permissions are managed locally.

Users receive no access by default. Administrators grant read or read-and-write permissions for individual organizational units.

The design also supports delegated permission management, allowing authorized plan owners to manage permissions within their assigned units.

**Why this approach?**

It separates user identity from application authorization and ensures that access is granted according to actual responsibilities rather than simply a user's university department.

### 3.5 Application-Managed Sessions and Administration

Although SSO verifies user identity, the application maintains its own sessions and administrative authorization.

This allows the application to manage session expiration, revocation, and local administrative privileges independently.

Administrator assignments are stored separately because the exact SSO identifiers and position titles are still awaiting confirmation. This avoids hardcoding unverified organizational information.

### 3.6 Approval and Accountability

Plans and reports follow an initial approval lifecycle:

`DRAFT → PENDING → APPROVED`

Approval events are stored separately in `approval_history`, rather than relying only on the current status of a record.

This preserves who submitted or approved a record and when the action occurred.

### 3.7 Historical Preservation Through Soft Deletion and Revision Tracking

Permanent deletion of business records is not permitted.

Instead, the design uses soft deletion, preserving records while marking them as deleted. Deletion reasons are maintained separately.

The database also distinguishes between:

- **Activity logs:** Record what action was performed, by whom, and when.
- **Record revisions:** Preserve previous versions of edited records.
- **Deletion records:** Preserve deletion reasons and responsible users.
- **Approval history:** Preserve submission and approval events.

This separation provides accountability and historical traceability without mixing unrelated responsibilities into one table.

## 4. Data Integrity, Security, and Best Practices

The database design incorporates the following important practices:

- **Relational normalization:** Reduces unnecessary duplication and keeps information organized.
- **Primary and foreign keys:** Maintain reliable relationships between records.
- **Unique and check constraints:** Prevent duplicate identities, invalid permissions, and invalid percentage values.
- **Date-range validation:** Prevents overlapping weekly plans for the same organizational unit.
- **Transactional operations:** Ensure that important changes and their corresponding audit records succeed or fail together.
- **Least-privilege access:** Users receive only the permissions required for their responsibilities.
- **Historical preservation:** Past records remain available and protected from unauthorized modification.
- **Appropriate indexing:** Supports efficient searching and retrieval as the database grows.

The database will use PostgreSQL, which provides the relational integrity, transaction management, indexing, and data types required by this design.

## 5. Important Business Rules Reflected in the Design

The database structure supports the following agreed rules:

1. The system manages eleven organizational units.
2. Users must receive explicit permissions before accessing unit records.
3. Weekly plans belonging to the same unit cannot have overlapping date ranges.
4. Uncompleted weekly activities can be carried over while preserving their history.
5. Quarterly, half-year, and annual plans and reports require administrative approval.
6. Approved records and records belonging to ended periods are protected from ordinary-user modifications.
7. Administrators may make permitted corrections to protected records, with reasons recorded.
8. Business records cannot be permanently deleted.
9. Every action other than viewing must be recorded in the activity log.
10. Historical plans, reports, deletion events, and revisions must remain traceable.

## 6. Items Awaiting Final Confirmation

The overall database structure is sufficiently defined to begin development. However, the following details require confirmation before the affected features are finalized:

- Exact SSO identifiers and position titles used to determine administrator privileges.
- Final quarterly, half-year, and annual report templates.
- Percentage calculation and measurement rules.
- Whether reports require additional rejection or revision stages.
- Whether detailed edit history should be visible to ordinary authorized users or administrators only.
- Whether the Ethiopian business year will be supplied by the frontend or derived by the backend.

These details will be incorporated without changing the fundamental database architecture unless the confirmed requirements justify doing so.

## 7. Conclusion

The proposed database design provides a centralized and structured foundation for the AASTU Gibi Gubae Planning and Reporting System.

Its main strengths are the separation of planning and reporting responsibilities, explicit access control, traceable task carry-over, controlled approval workflows, and preservation of historical information.

The design follows established relational database practices while avoiding unnecessary architectural complexity. It is intended to meet the current requirements and remain maintainable and adaptable as the system evolves.

---

## References

1. AASTU Gibi Gubae, Planning Sub-department. *Software Requirements Specification: Planning and Reporting System*, Version 0.1, December 12, 2026.
2. PostgreSQL Global Development Group. *PostgreSQL Documentation*. https://www.postgresql.org/docs/
3. Elmasri, R., and Navathe, S. B. *Fundamentals of Database Systems*. Pearson. (Relational database concepts, normalization, and integrity constraints.)
4. Silberschatz, A., Korth, H. F., and Sudarshan, S. *Database System Concepts*. McGraw-Hill. (Relational modeling, transactions, and database design principles.)
