# Invitations

> **Status:** Done · **Last updated:** 2026-12-30

## Purpose
Nobody can register on their own. People join an organization by invitation: the PlanX team invites an organization's first Admin, and Admins invite everyone else.

## Where the code lives
| Part | Location | Role |
|---|---|---|
| Rules and data | `user/UserInvitations.java`, `user/service/UserInvitationService.java`, `user/domain/Membership.java` | Invite, renew, withdraw, accept |
| Links, limits, e-mails | `auth/service/InvitationService.java`, `InvitationMailer.java` | Connects the rules with tokens and e-mails |
| API | `auth/web/InvitationController.java`, `AdminInvitationController.java`, `ReceivedInvitationController.java` | For Admins / for the PlanX team / for those invited |
| Admin page | `features/invitations/components/InviteForm.tsx`, `InvitationList.tsx`, `pages/BenutzerPage.tsx` | `/benutzer` |
| New people | `features/invitations/components/AcceptInvitationLink.tsx` | `/einladung-annehmen` |
| Existing users | `features/invitations/components/ReceivedInvitations.tsx` | `/einladungen` |
| Tests | `UserInvitationsTests`, `InvitationApiTests`, `EmailTests` | Rules, API, e-mails |
| Super Admin | `features/organizations/components/AdminInvitationsDialog.tsx` | Same form and list, opened from `/organisationen` |

## How it works
An invitation is a membership with the status `INVITED`. It gives no access until it is accepted.

```
Admin invites an address
  ├─ no account yet → user with status INVITED → e-mail with a one-time link
  │                   → /einladung-annehmen: name + password → sign in
  └─ has an account → e-mail without a token
                      → sign in → /einladungen: "Annehmen"
```

## API
| Who | Endpoint | Answer |
|---|---|---|
| Admin | `GET /api/invitations` | Open and expired invitations |
| Admin | `POST /api/invitations` (`email`, `role`) | `201`, or `409` if already invited or a member |
| Admin | `POST /api/invitations/{id}/resend` | `200`, valid for 7 more days |
| Admin | `DELETE /api/invitations/{id}` | `204` |
| Super Admin | `GET /api/admin/organizations/{organizationId}/invitations` | Invitations of Admins only |
| Super Admin | `POST /api/admin/organizations/{organizationId}/invitations` (`email`) | `201`, the role is always Admin |
| Super Admin | `POST /api/admin/organizations/{organizationId}/invitations/{id}/resend`| `200`, or `404` if it isn't an Admin invitation |
| Super Admin | `DELETE /api/admin/organizations/{organizationId}/invitations/{id}` | `204`, or `404` if it isn't an Admin invitation |
| Anyone with the link | `POST /api/auth/invitation-link/check` (`token`) | E-mail address and organization names, or `410` |
| Anyone with the link | `POST /api/auth/invitation-link/accept` (`token`, `fullName`, `password`) | `204`, `400` or `410` |
| Signed in | `GET /api/auth/invitations` | Own open invitations |
| Signed in | `POST /api/auth/invitations/{id}/accept` | `204` or `404` |

## Key decisions
- **Admins only act on the organization of their session.** The API never takes its ID from the request.
- **Valid for 7 days** (`planx.auth.links`). An expired invitation stays in the list and can be sent again.
- **One link per person.** A new invitation cancels the older link, but the new link accepts the
  invitations of all organizations. The page names them.
- **Existing users keep their password.** Their e-mail contains no token, so it is useless to others.
- **Data protection:** withdrawing an invitation deletes a person who never joined anywhere.
- **Admins aren't told whether someone already uses PlanX** in another organization.
- **Someone without an organization can sign in only if they have an open invitation.**
- **At most 50 invitation e-mails per organization per hour.**

## Current limitations / TODO
- `/benutzer` only shows invitations. The list of users, changing roles and disabling people come later.
- People who never accept stay in the list until an Admin withdraws the invitation. A cleanup job is missing.
- A failed e-mail is only logged. The Admin can send the invitation again.
- The e-mail limit is kept in memory per server.
