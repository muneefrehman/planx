package com.planx.administration.web;

import com.planx.organization.OrganizationNameTakenException;
import com.planx.organization.OrganizationNotFoundException;
import com.planx.subscription.PlanNotFoundException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.util.Map;

/** Turns errors of this module into ProblemDetail with German texts. */
@RestControllerAdvice(assignableTypes = OrganizationManagementController.class)
class AdministrationExceptionHandler {

    @ExceptionHandler(OrganizationNotFoundException.class)
    ProblemDetail organizationNotFound() {
        return problem(HttpStatus.NOT_FOUND, "Nicht gefunden", "Diese Organisation gibt es nicht.");
    }

    @ExceptionHandler(OrganizationNameTakenException.class)
    ProblemDetail nameTaken() {
        return fieldProblem(HttpStatus.CONFLICT, "name", "Es gibt bereits eine Organisation mit diesem Namen.");
    }

    @ExceptionHandler(PlanNotFoundException.class)
    ProblemDetail planNotFound() {
        return fieldProblem(HttpStatus.BAD_REQUEST, "planCode", "Diesen Tarif gibt es nicht.");
    }

    /** Same format as a failed @Valid, so the frontend can show the text at the field. */
    private static ProblemDetail fieldProblem(HttpStatus status, String field, String message) {
        ProblemDetail problem = problem(status, "Ungültige Eingabe", message);
        problem.setProperty("errors", Map.of(field, message));
        return problem;
    }

    private static ProblemDetail problem(HttpStatus status, String title, String detail) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(status, detail);
        problem.setTitle(title);
        return problem;
    }

}
