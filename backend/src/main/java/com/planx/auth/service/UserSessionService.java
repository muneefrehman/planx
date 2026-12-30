package com.planx.auth.service;

import com.planx.auth.UserSessions;
import lombok.RequiredArgsConstructor;
import org.springframework.session.FindByIndexNameSessionRepository;
import org.springframework.session.Session;
import org.springframework.stereotype.Service;

import java.util.UUID;

@Service
@RequiredArgsConstructor
class UserSessionService implements UserSessions {

    private final FindByIndexNameSessionRepository<? extends Session> sessions;

    @Override
    public void endAll(UUID userId) {
        // Sessions are stored under PlanxPrincipal.getName(), which is the user ID
        sessions.findByPrincipalName(userId.toString()).keySet().forEach(sessions::deleteById);
    }

}
