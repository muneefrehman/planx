package com.planx.shared.config;

import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableAsync;

/** Allows @Async: the method runs in the background and the caller doesn't wait for it. */
@Configuration
@EnableAsync
class AsyncConfig {
}
