# Entity Relationships

**Status:** `CONFIRMED` logical relationships.

```text
users
  |----< user_permissions >---- organizational_units
  |
  |----< user_sessions
  |
  |----< plans (created_by)
  |
  |----< reports (created_by)
  |
  |----< approval_history (performed_by)
  |
  |----< activity_logs
  |
  |----< deletion_records (deleted_by)
  |
  |----< record_revisions (edited_by)


organizational_units
  |
  |----< plans
  |
  |----< reports
  |
  |----< user_permissions
  |
  |----< activity_logs (unit_id, nullable)


plans
  |
  |----< plan_items
  |
  |---- executive_committees (annual plans only)


plan_items
  |
  |---- carried_over_from_id ----> plan_items


reports
  |
  |----< report_items


approval_history        (polymorphic: record_type + record_id -> plans | reports)
activity_logs           (optional polymorphic: record_type + record_id)
deletion_records        (polymorphic: record_type + record_id)
record_revisions        (polymorphic: record_type + record_id)
```

## Cardinalities

- A user can have many permission assignments; each unit-scoped permission belongs to one user and one unit.
- `GLOBAL_ALL` belongs to one user and has no unit. `GLOBAL_ALL` and `UNIT_ALL` are permission bundles in `user_permissions`, not roles or administrator assignments; there is no separate assignment entity/table.
- A user can belong to many sessions.
- An organizational unit can have many plans and many reports.
- A plan can contain many plan items; each item belongs to one plan.
- A plan item can reference another plan item as its immediate carry-over predecessor.
- An executive committee can be associated with multiple annual plans; an annual plan references one committee.
- A report can contain many report items; each item belongs to one report.
- A plan or report can have many approval-history entries.
- Users/units referenced by historical records remain valid; records are not hard-deleted.

## Polymorphic references

`approval_history`, `activity_logs`, `deletion_records`, and `record_revisions` use `record_type` + `record_id`. PostgreSQL foreign keys cannot reference multiple tables, so application services must validate that the target exists and matches the stated type.
