package com.planx.auth.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.security.config.annotation.method.configuration.EnableMethodSecurity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.config.annotation.web.configurers.CsrfConfigurer;
import org.springframework.security.config.annotation.web.configurers.RequestCacheConfigurer;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.HttpStatusEntryPoint;
import org.springframework.security.web.context.HttpSessionSecurityContextRepository;
import org.springframework.security.web.context.SecurityContextHolderFilter;
import org.springframework.security.web.context.SecurityContextRepository;

@Configuration
@EnableMethodSecurity // allows @PreAuthorize("hasRole('ADMIN')") on methods
class SecurityConfig {

    @Bean
    SecurityContextRepository securityContextRepository() {
        // stores the logged-in user in the (Spring Session JDBC) session
        return new HttpSessionSecurityContextRepository();
    }

    @Bean
    SecurityFilterChain securityFilterChain(
        HttpSecurity http, SecurityContextRepository securityContextRepository, AuthProperties properties)
        throws Exception {
        http
            // which URLs are open
            .authorizeHttpRequests(auth -> auth
                .requestMatchers(HttpMethod.GET, "/api/auth/csrf").permitAll()
                .requestMatchers(HttpMethod.POST, "/api/auth/login").permitAll()
                .requestMatchers(HttpMethod.POST, "/api/auth/password-reset/**").permitAll()
                .requestMatchers(HttpMethod.POST, "/api/auth/invitation-link/**").permitAll()
                .requestMatchers("/actuator/health", "/actuator/info").permitAll()
                .requestMatchers("/error").permitAll()
                .requestMatchers("/api/admin/**").hasRole("SUPER_ADMIN")
                .requestMatchers("/api/**").authenticated()
                .anyRequest().denyAll())
            // CSRF for a single-page app: XSRF-TOKEN cookie (readable by JS), X-XSRF-TOKEN header
            .csrf(CsrfConfigurer::spa)
            // our own session-based login, so turn off Spring's built-in variants
            .formLogin(AbstractHttpConfigurer::disable)
            .httpBasic(AbstractHttpConfigurer::disable)
            .logout(AbstractHttpConfigurer::disable)
            // the logged-in user lives in the session
            .securityContext(sc -> sc.securityContextRepository(securityContextRepository))
            .requestCache(RequestCacheConfigurer::disable)
            // not logged in: plain 401 for the React app, no redirect to a login page
            .exceptionHandling(ex -> ex.authenticationEntryPoint(
                new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)
            ))
            // 12-hour absolute limit, checked before the user is loaded from the session
            .addFilterBefore(
                new AbsoluteSessionTimeoutFilter(properties.sessionAbsoluteTimeout()), SecurityContextHolderFilter.class
            );
        return http.build();

    }
}
