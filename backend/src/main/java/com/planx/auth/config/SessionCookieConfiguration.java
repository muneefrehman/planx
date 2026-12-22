package com.planx.auth.config;

import java.time.Duration;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.boot.context.properties.PropertyMapper;
import org.springframework.boot.web.server.Cookie;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.session.web.http.CookieSerializer;
import org.springframework.session.web.http.DefaultCookieSerializer;

/**
 * The session cookie, built from server.servlet.session.cookie.* in application*.yml.
 *
 * <p>Spring Boot only applies those settings when it starts its own web server. In tests (and
 * in a WAR deployment) it would silently fall back to "SESSION" without HttpOnly. Defining the
 * cookie here makes it the same everywhere.
 */
@Configuration
class SessionCookieConfiguration {

    @Bean
    @ConfigurationProperties("server.servlet.session.cookie")
    Cookie sessionCookieSettings() {
        return new Cookie();
    }

    @Bean
    CookieSerializer cookieSerializer(Cookie sessionCookieSettings) {
        DefaultCookieSerializer serializer = new DefaultCookieSerializer();
        PropertyMapper map = PropertyMapper.get();
        map.from(sessionCookieSettings::getName).to(serializer::setCookieName);
        map.from(sessionCookieSettings::getPath).to(serializer::setCookiePath);
        map.from(sessionCookieSettings::getHttpOnly).to(serializer::setUseHttpOnlyCookie);
        map.from(sessionCookieSettings::getSecure).to(serializer::setUseSecureCookie);
        map.from(sessionCookieSettings::getMaxAge).as(Duration::getSeconds).as(Math::toIntExact).to(serializer::setCookieMaxAge);
        map.from(sessionCookieSettings::getSameSite).to(sameSite -> serializer.setSameSite(sameSite.attributeValue()));
        return serializer;
    }
}
