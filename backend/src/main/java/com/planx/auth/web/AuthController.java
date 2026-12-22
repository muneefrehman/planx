package com.planx.auth.web;

import com.planx.auth.mapper.AuthWebMapper;
import com.planx.auth.service.AuthService;
import com.planx.auth.service.LoginResult;
import com.planx.shared.security.CurrentUser;
import com.planx.shared.security.PlanxPrincipal;
import com.planx.subscription.domain.Plan;
import com.planx.user.UserAccount;
import com.planx.user.UserAccounts;
import com.planx.user.UserStatus;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.context.SecurityContext;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.context.SecurityContextHolderStrategy;
import org.springframework.security.web.context.SecurityContextRepository;
import org.springframework.security.web.csrf.CsrfToken;
import org.springframework.web.bind.annotation.*;

/** Login API. The rules live in AuthService; this class only deals with HTTP and the session. */
@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
class AuthController {

    private final AuthService authService;
    private final UserAccounts userAccounts;
    private final AuthWebMapper mapper;
    private final SecurityContextRepository securityContextRepository;
    private final SecurityContextHolderStrategy contextHolder = SecurityContextHolder.getContextHolderStrategy();

    /** Sets the XSRF-TOKEN cookie. The frontend calls this once before the first POST. */
    @GetMapping("/csrf")
    ResponseEntity<Void> csrf(CsrfToken csrfToken) {
        csrfToken.getToken();
        return ResponseEntity.noContent().build();
    }

    @PostMapping("/login")
    SessionResponse login(@Valid @RequestBody LoginRequest body, HttpServletRequest request, HttpServletResponse response) {
        LoginResult result = authService.login(body.email(), body.password(), request.getRemoteAddr());

        // Always start a brand-new session on login, so an old session ID can't be reused (session fixation).
        HttpSession oldSession = request.getSession(false);
        if (oldSession != null) {
            oldSession.invalidate();
        }
        request.getSession(true);

        storeInSession(result.principal(), request, response);
        return sessionResponse(result.principal());
    }

    @PostMapping("/select-organization")
    SessionResponse selectOrganization(
        @Valid @RequestBody SelectOrganizationRequest body,
        HttpServletRequest request,
        HttpServletResponse response
    ) {
        PlanxPrincipal principal = authService.selectOrganization(CurrentUser.get(), body.organizationId());

        request.changeSessionId();
        storeInSession(principal, request, response);
        return sessionResponse(principal);
    }

    /** Who is logged in? The frontend calls this when the app starts. */
    @GetMapping("/me")
    ResponseEntity<SessionResponse> me(HttpServletRequest request) {
        PlanxPrincipal principal = CurrentUser.get();
        UserAccount account = userAccounts.findById(principal.userId()).orElse(null);

        if (account == null || account.status() != UserStatus.ACTIVE) {
            // The account was deleted or disabled since login: end this session.
            endSession(request);
            return ResponseEntity.status(401).build();
        }

        return ResponseEntity.ok(mapper.toSessionResponse(account, principal, authService.activeOrganizations(principal.userId())));
    }

    @PostMapping("/logout")
    ResponseEntity<Void> logout(HttpServletRequest request) {
        endSession(request);
        return ResponseEntity.noContent().build();
    }

    private void storeInSession(PlanxPrincipal principal, HttpServletRequest request, HttpServletResponse response) {
        SecurityContext context = contextHolder.createEmptyContext();
        context.setAuthentication(
            UsernamePasswordAuthenticationToken.authenticated(principal, null, principal.authorities())
        );
        contextHolder.setContext(context);
        securityContextRepository.saveContext(context, request, response);
    }

    private SessionResponse sessionResponse(PlanxPrincipal principal) {
        UserAccount account = userAccounts.findById(principal.userId()).orElseThrow();
        return mapper.toSessionResponse(account, principal, authService.activeOrganizations(principal.userId()));
    }

    private void endSession(HttpServletRequest request) {
        HttpSession session = request.getSession(false);
        if (session != null) {
            session.invalidate();
        }
        contextHolder.clearContext();
    }

}
