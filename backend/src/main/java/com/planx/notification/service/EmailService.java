package com.planx.notification.service;

import com.planx.notification.Emails;
import com.planx.notification.config.EmailProperties;
import jakarta.mail.MessagingException;
import jakarta.mail.internet.MimeMessage;
import lombok.RequiredArgsConstructor;
import org.springframework.mail.MailPreparationException;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.mail.javamail.MimeMessageHelper;
import org.springframework.stereotype.Service;
import org.thymeleaf.ITemplateEngine;
import org.thymeleaf.context.Context;

import java.io.UnsupportedEncodingException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.Locale;
import java.util.Map;

@Service
@RequiredArgsConstructor
class EmailService implements Emails {

    private static final String SENDER_NAME = "PlanX";

    private final JavaMailSender mailSender;
    private final ITemplateEngine templateEngine;
    private final EmailProperties properties;

    @Override
    public void sendPasswordReset(String to, String fullName, String token, Duration validity) {
        // After "#", so the browser never sends the token to a server, and it can't end up in a log
        String link = properties.frontendUrl() + "/passwort-zuruecksetzen#token="  + token;

        send(to, new EmailContent(
            "Passwort zurücksetzen",
            "Guten Tag " + fullName + ",",
            "für Ihr PlanX-Konto wurde ein neues Passwort angefordert. "
                + "Über den folgenden Link können Sie es festlegen.",
            "Neues Passwort festlegen",
            link,
            "Der Link ist " + validity.toMinutes() + " Minuten gültig und funktioniert nur einmal. "
                + "Falls Sie das nicht angefordert haben, können Sie diese E-Mail ignorieren. "
                + "Ihr Passwort bleibt dann unverändert."
        ));
    }

    private void send(String to, EmailContent content) {
        MimeMessage message = mailSender.createMimeMessage();
        try {
            var helper = new MimeMessageHelper(message, true, StandardCharsets.UTF_8.name());
            helper.setFrom(properties.mail().from(), SENDER_NAME);
            helper.setTo(to);
            helper.setSubject(content.subject());
            helper.setText(content.asPlainText(), asHtml(content));
            message.setHeader("Auto-Submitted", "auto-generated"); // no out-of-office replies, please
        } catch (MessagingException | UnsupportedEncodingException e) {
            throw new MailPreparationException("Could not create the e-mail", e);
        }
        mailSender.send(message);
    }

    private String asHtml(EmailContent content) {
        return templateEngine.process("email/message", new Context(Locale.GERMAN, Map.of("content", content)));
    }

}
