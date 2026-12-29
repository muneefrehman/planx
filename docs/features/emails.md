# E-mails

> **Status:** Password reset done · Invitations: planned · **Last updated:** 2026-12-29

## Purpose
PlanX sends German e-mails, for example the link for a new password. Every e-mail has an HTML
and a plain-text version.

## Where the code lives
| Part | Location |
|---|---|
| Public API | `backend/src/main/java/com/planx/notification/Emails.java` |
| Sending | `notification/service/EmailService.java` |
| Texts of one e-mail | `notification/service/EmailContent.java` |
| HTML template | `backend/src/main/resources/templates/email/message.html` |
| Settings | `notification/config/EmailProperties.java`, `spring.mail` and `planx.mail` in `application*.yml` |
| Tests | `EmailTests` (sends to a real Mailpit container) |

## How it works
Other modules call a method on `Emails`. `EmailService` writes the texts, fills in the template
and hands the e-mail to the SMTP server. Locally that is Mailpit: http://localhost:8025.
No real e-mails are sent from a development machine.

## Settings for staging and production
| Variable | Meaning |
|---|---|
| `MAIL_HOST`, `MAIL_PORT` | SMTP server (default port 587) |
| `MAIL_USERNAME`, `MAIL_PASSWORD` | SMTP login; never commit these |
| `MAIL_FROM` | Sender address |
| `FRONTEND_URL` | Start of all links, without a slash at the end |

## Key decisions
- **One template for all e-mails.** Only the texts differ, and they are written in Java once for both versions.
- **Always `th:text`, never `th:utext`**, so HTML in a name is shown as plain text.
- **Encryption is required** (`starttls.required`) outside the local profile.
- **A mail server problem doesn't mark the app as down** (`management.health.mail.enabled: false`).

## How to extend it
1. Add a method to `Emails`.
2. Implement it in `EmailService` with a new `EmailContent`.
3. Add a test to `EmailTests`.

Call it from a background method (`@Async`) if the user shouldn't wait for the mail server.

## Current limitations / TODO
- The e-mail provider and sender address for production are not chosen yet.
- Failed e-mails are logged but not sent again.
- The template colours are placeholders until the design is final.
