package com.sha.voice.client;

import com.sha.voice.config.VoiceProperties;
import com.sha.voice.dto.TranscriptionResponse;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.web.client.RestClient;
import org.springframework.web.multipart.MultipartFile;

@Component
public class FasterWhisperClient {

    private final VoiceProperties properties;
    private final RestClient restClient;


    public FasterWhisperClient(VoiceProperties properties) {
        this.properties = properties;
        this.restClient = RestClient.builder()
                .baseUrl(properties.baseUrl())
                .build();
    }

    public TranscriptionResponse transcribe(MultipartFile audio) {
        LinkedMultiValueMap<String, Object> map = new LinkedMultiValueMap<>();
        map.add("file", audio.getResource());
        map.add("model", properties.model());
        map.add("language", properties.language());
        map.add("response_format", "json");
        return restClient.post()
                .uri("/v1/audio/transcriptions")
                .contentType(MediaType.MULTIPART_FORM_DATA)
                .body(map)
                .retrieve()
                .body(TranscriptionResponse.class);
    }
}
