package com.planx.shared.web;

import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.util.LinkedHashMap;
import java.util.Map;

/** Invalid requests to any controller: always the same ProblemDetail format with German texts. */
@RestControllerAdvice
class InvalidRequestHandler {

    /** @Valid failed: one German message per field, e.g. {"errors": {"email": "Bitte geben sie ..."}}. */
    @ExceptionHandler(MethodArgumentNotValidException.class)
    ProblemDetail invalidInput(MethodArgumentNotValidException e) {
        Map<String, String> errors = new LinkedHashMap<>();
        for (FieldError error : e.getBindingResult().getFieldErrors()) {
            errors.putIfAbsent(error.getField(), error.getDefaultMessage());
        }
        ProblemDetail problem = problem("Ungültige Eingabe", "Bitte prüfen Sie Ihre Eingaben.");
        problem.setProperty("errors", errors);
        return problem;
    }

    /** Body missing or not valid JSON. */
    @ExceptionHandler(HttpMessageNotReadableException.class)
    ProblemDetail unreadableBody() {
        return problem("Ungültige Anfrage", "Die Anfrage konnte nicht gelesen werden.");
    }

    private static ProblemDetail problem(String title, String detail) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, detail);
        problem.setTitle(title);
        return problem;
    }

}
