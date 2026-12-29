package com.planx.auth.web;

import com.planx.auth.service.PasswordResetService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

/** Password reset API. Works without login; the token is always in the body, never in the URL. */
@RestController
@RequestMapping("/api/auth/password-reset")
@RequiredArgsConstructor
public class PasswordResetController {

    private final PasswordResetService passwordReset;

    /** Always 202, whether the account exists or not. */
    @PostMapping("/request")
    @ResponseStatus(HttpStatus.ACCEPTED)
    void request(@Valid @RequestBody PasswordResetRequest body, HttpServletRequest request) {
        passwordReset.request(body.email(), request.getRemoteAddr());
    }

    /** 204 if the link can still be used, otherwise 410 */
    @PostMapping("/check")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void check(@Valid @RequestBody PasswordResetCheckRequest body) {
        passwordReset.check(body.token());
    }

    @PostMapping("/confirm")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void confirm(@Valid @RequestBody PasswordResetConfirmRequest body) {
        passwordReset.confirm(body.token(), body.password());
    }

}
