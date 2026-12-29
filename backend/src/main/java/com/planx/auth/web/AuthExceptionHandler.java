package com.planx.auth.web;

import com.planx.auth.service.LoginFailedException;
import com.planx.auth.service.OrganizationNotAvailableException;
import com.planx.auth.service.TooManyLoginAttemptsException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import com.planx.auth.service.InvalidLinkException;
import com.planx.auth.service.TooManyResetRequestsException;
import com.planx.auth.service.WeakPasswordException;
import com.planx.auth.service.InvitationNotFoundException;
import com.planx.auth.service.TooManyInvitationsException;
import com.planx.user.InvitationNotPossibleException;

import java.util.LinkedHashMap;
import java.util.Map;

/** Turns auth errors into ProblemDetail (RFC 9457) with German texts. Only for this package. */
@RestControllerAdvice(
    assignableTypes = {
        AuthController.class,
        PasswordResetController.class,
        InvitationController.class,
        ReceivedInvitationController.class
    })
class AuthExceptionHandler {

    @ExceptionHandler(LoginFailedException.class)
    ProblemDetail loginFailed(LoginFailedException e) {
        return switch (e.getReason()) {
            case INVALID_CREDENTIALS -> problem(
                HttpStatus.UNAUTHORIZED, "Anmeldung fehlgeschlagen", "E-Mail-Adresse oder Passwort ist falsch."
            );
            case ACCOUNT_LOCKED -> problem(
                HttpStatus.LOCKED,
                "Konto vorübergehend gesperrt",
                "Zu viele falsche Anmeldeversuche. Bitte versuchen Sie es in 15 Minuten erneut."
            );
            case NO_ACTIVE_ORGANIZATION -> problem(
                HttpStatus.FORBIDDEN,
                "Kein Zugang",
                "Ihr Konto ist keiner aktiven Organisation zugeordnet. Bitte wenden Sie sich an Ihre Verwaltung."
            );
        };
    }

    @ExceptionHandler(TooManyLoginAttemptsException.class)
    ProblemDetail tooManyAttempts() {
        return problem(
            HttpStatus.TOO_MANY_REQUESTS,
            "Zu viele Anmeldeversuche",
            "Bitte warten Sie eine Minute und versuchen Sie es dann erneut.");
    }

    @ExceptionHandler(OrganizationNotAvailableException.class)
    ProblemDetail organizationNotAvailable() {
        return problem(
            HttpStatus.FORBIDDEN, "Organisation nicht verfügbar", "Sie haben keinen Zugang zu dieser Organisation.");
    }

    @ExceptionHandler(TooManyResetRequestsException.class)
    ProblemDetail tooManyResetRequests() {
        return problem(
            HttpStatus.TOO_MANY_REQUESTS,
            "Zu viele Anfragen",
            "Bitte warten Sie 15 Minuten und versuchen Sie es dann erneut.");
    }

    @ExceptionHandler(InvalidLinkException.class)
    ProblemDetail invalidLink() {
        return problem(
            HttpStatus.GONE,
            "Link ungültig",
            "Dieser Link ist abgelaufen oder wurde bereits verwendet. Bitte fordern Sie einen neuen an.");
    }

    @ExceptionHandler(InvitationNotPossibleException.class)
    ProblemDetail invitationNotPossible(InvitationNotPossibleException e) {
        return problem(
            HttpStatus.CONFLICT,
            "Einladung nicht möglich",
            switch (e.getReason()) {
                case ALREADY_INVITED -> "Diese Person ist bereits eingeladen. Sie können die Einladung erneut senden.";
                case ALREADY_MEMBER -> "Diese Person gehört bereits zu Ihrer Organisation.";
                case MEMBERSHIP_DISABLED -> "Diese Person ist in Ihrer Organisation deaktiviert.";
                case ACCOUNT_DISABLED -> "Diese Person kann nicht eingeladen werden. Bitte wenden Sie sich an PlanX.";
            });
    }

    @ExceptionHandler(InvitationNotFoundException.class)
    ProblemDetail invitationNotFound() {
        return problem(
            HttpStatus.NOT_FOUND,
            "Einladung nicht gefunden",
            "Diese Einladung gibt es nicht mehr. Sie wurde angenommen, zurückgezogen oder ist abgelaufen.");
    }

    @ExceptionHandler(TooManyInvitationsException.class)
    ProblemDetail tooManyInvitations() {
        return problem(
            HttpStatus.TOO_MANY_REQUESTS,
            "Zu viele Einladungen",
            "Ihre Organisation hat sehr viele Einladungen verschickt. Bitte versuchen Sie es in einer Stunde erneut.");
    }

    /** Same format as a failed @Valid, so the frontend can show the text at the password field. */
    @ExceptionHandler(WeakPasswordException.class)
    ProblemDetail weakPassword(WeakPasswordException e) {
        ProblemDetail problem = problem(HttpStatus.BAD_REQUEST, "Ungültige Eingabe", "Bitte prüfen Sie Ihre Eingaben.");
        problem.setProperty("errors", Map.of("password", e.getMessage()));
        return problem;
    }

    /** @Valid failed: one German message per field, e.g. {"errors": {"email": "Bitte geben Sie ..."}}. */
    @ExceptionHandler(MethodArgumentNotValidException.class)
    ProblemDetail invalidInput(MethodArgumentNotValidException e) {
        Map<String, String> errors = new LinkedHashMap<>();
        for (FieldError error : e.getBindingResult().getFieldErrors()) {
            errors.putIfAbsent(error.getField(), error.getDefaultMessage());
        }
        ProblemDetail problem = problem(HttpStatus.BAD_REQUEST, "Ungültige Eingabe", "Bitte prüfen Sie Ihre Eingaben.");
        problem.setProperty("errors", errors);
        return problem;
    }

    /** Body missing or not valid JSON. */
    @ExceptionHandler(HttpMessageNotReadableException.class)
    ProblemDetail unreadableBody() {
        return problem(HttpStatus.BAD_REQUEST, "Ungültige Anfrage", "Die Anfrage konnte nicht gelesen werden.");
    }

    private static ProblemDetail problem(HttpStatus status, String title, String detail) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(status, detail);
        problem.setTitle(title);
        return problem;
    }

}
