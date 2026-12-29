package com.planx.auth.web;

import com.planx.auth.service.InvitationLink;
import com.planx.auth.service.InvitationService;
import com.planx.auth.service.ReceivedInvitation;
import com.planx.shared.security.CurrentUser;
import jakarta.validation.Valid;
import java.util.List;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** For those who were invited: with the link (no account yet) or logged in. */
@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
class ReceivedInvitationController {

    private final InvitationService invitations;

    /** Works without login. The token is always in the body, never in the URL. */
    @PostMapping("/invitation-link/check")
    InvitationLink checkLink(@Valid @RequestBody InvitationLinkCheckRequest body) {
        return invitations.checkLink(body.token());
    }

    /** Works without login. Afterwards the person logs in with the new password. */
    @PostMapping("/invitation-link/accept")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void acceptWithLink(@Valid @RequestBody InvitationLinkAcceptRequest body) {
        invitations.acceptWithLink(body.token(), body.fullName(), body.password());
    }

    @GetMapping("/invitations")
    List<ReceivedInvitation> list() {
        return invitations.findReceived(CurrentUser.get().userId());
    }

    @PostMapping("/invitations/{id}/accept")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void accept(@PathVariable UUID id) {
        invitations.accept(CurrentUser.get().userId(), id);
    }
}
