package com.planx;

import static org.assertj.core.api.Assertions.assertThat;

import com.planx.notification.Emails;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;

/** Sends real e-mails to a Mailpit container and reads them back. */
@SpringBootTest
@Import(TestcontainersConfiguration.class)
class EmailTests {

    private static final int SMTP_PORT = 1025;
    private static final int WEB_PORT = 8025;

    private static final GenericContainer<?> mailpit = new GenericContainer<>("axllent/mailpit:latest")
        .withExposedPorts(SMTP_PORT, WEB_PORT)
        .waitingFor(Wait.forHttp("/readyz").forPort(WEB_PORT));

    @Autowired Emails emails;

    @DynamicPropertySource
    static void useMailpitContainer(DynamicPropertyRegistry registry) {
        mailpit.start();
        registry.add("spring.mail.host", mailpit::getHost);
        registry.add("spring.mail.port", () -> mailpit.getMappedPort(SMTP_PORT));
    }

    @AfterAll
    static void stopMailpit() {
        mailpit.stop();
    }

    @Test
    void sendsThePasswordResetLinkInGerman() throws Exception {
        emails.sendPasswordReset("erika@example.com", "Erika Müller", "secret-token", Duration.ofMinutes(30));

        String link = "http://localhost:5173/passwort-zuruecksetzen#token=secret-token";
        assertThat(get("/view/latest.txt"))
            .contains("Guten Tag Erika Müller,", "Über den folgenden Link", "30 Minuten gültig", link);
        assertThat(get("/view/latest.html")).contains("Guten Tag Erika Müller,", "href=\"" + link + "\"");
        assertThat(get("/api/v1/message/latest"))
            .contains("erika@example.com", "noreply@planx.test", "Passwort zurücksetzen");
    }

    @Test
    void htmlInANameIsShownAsText() throws Exception {
        emails.sendPasswordReset(
            "erika@example.com", "<img src=x onerror=alert(1)>", "secret-token", Duration.ofMinutes(30));

        assertThat(get("/view/latest.html")).contains("&lt;img src=x").doesNotContain("<img");
    }

    @Test
    void sendsAnInvitationToSomeoneNew() throws Exception {
        emails.sendInvitation("neu@example.com", "Bildungsträger Süd", "secret-token", Duration.ofDays(7));

        assertThat(get("/view/latest.txt"))
            .contains(
                "Bildungsträger Süd hat Sie eingeladen",
                "7 Tage gültig",
                "http://localhost:5173/einladung-annehmen#token=secret-token");
    }

    @Test
    void sendsAnInvitationToSomeoneWithAnAccount() throws Exception {
        emails.sendInvitationToExistingUser(
            "erika@example.com", "Erika Müller", "Bildungsträger Süd", Duration.ofDays(7));

        assertThat(get("/view/latest.txt"))
            .contains("Guten Tag Erika Müller,", "bestehenden Konto", "http://localhost:5173/einladungen")
            .doesNotContain("token");
    }

    private static String get(String path) throws IOException, InterruptedException {
        URI uri = URI.create("http://" + mailpit.getHost() + ":" + mailpit.getMappedPort(WEB_PORT) + path);
        try (HttpClient client = HttpClient.newHttpClient()) {
            HttpResponse<String> response =
                client.send(HttpRequest.newBuilder(uri).build(), HttpResponse.BodyHandlers.ofString());
            assertThat(response.statusCode()).isEqualTo(200);
            return response.body();
        }
    }
}
