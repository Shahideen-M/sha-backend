package com.sha.voice.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "sha.voice.stt")
public record VoiceProperties(
        String baseUrl,
        String model,
        String language
) {
}
