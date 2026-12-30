# Organizations (Super Admin)

> **Status:** Done · **Last updated:** 2026-12-30

## Purpose
The PlanX team (Super Admin) manages the organizations that use PlanX: create, edit, activate,
deactivate, choose a plan, and invite their Admins.

## Where the code lives
| Part | Location | Role |
|---|---|---|
| API and coordination | `administration/web/`, `administration/service/OrganizationManagementService.java` | Combines the modules below |
| Organizations | `organization/OrganizationAdministration.java` | Create, rename, activate, deactivate |
| Plans | `subscription/Subscriptions.java` | Available plans, current plan, change plan |
| User numbers | `user/OrganizationMembers.java` | Counts active members |
| Sign-out | `auth/UserSessions.java` | Ends all sessions of a user |
| Admin invitations | `auth/web/AdminInvitationController.java` | See [invitations.md](invitations.md) |
| Page | `features/organizations/`, `pages/OrganisationenPage.tsx` | `/organisationen` |
| Guard | `features/auth/components/RequireSuperAdmin.tsx` | Hides the page from everyone else |
| Tests | `OrganizationManagementApiTests`, `InvitationApiTests` | API end to end |

## API
Only for Super Admins. Everyone else gets `403`, or `401` without a login.

| Endpoint | Answer |
|---|---|
| `GET /api/admin/plans` | Plans we offer, smallest first |
| `GET /api/admin/organizations` | All organizations with plan and number of users |
| `POST /api/admin/organizations` (`name`, `planCode`) | `201`, or `409` if the name is taken |
| `PUT /api/admin/organizations/{id}` (`name`, `planCode`) | `200`, `404` or `409` |
| `POST /api/admin/organizations/{id}/deactivate` | `200` or `404` |
| `POST /api/admin/organizations/{id}/activate` | `200` or `404` |

## Key decisions
- **Data protection:** the PlanX team sees only the name, status, plan, number of users, creation date and
  invited Admins. No participant data, and no invitations of staff or coaches.
- **Deactivating blocks access but deletes nothing.** The new status is saved first, then all users of the
  organization are signed out. Users with another organization can sign in again and work there.
- **No deleting**, because training records usually have to be kept for years.
- **Changing the plan keeps the history:** the old subscription ends and a new one starts.
- **Names are unique**, regardless of upper and lower case.
- **Protected twice:** `SecurityConfig` covers `/api/admin/**`, and each controller checks the role as well.

## Current limitations / TODO
- Prices and user limits of the plans are placeholders until the business decides them.
- The user limit is shown but not enforced.
- The unique name is checked in the code, not by the database. Two requests at the same moment could both succeed.
- No search and no pages in the list yet.
- No online payment.
