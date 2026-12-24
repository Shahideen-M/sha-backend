package com.sha.voice.service;

import com.sha.voice.client.FasterWhisperClient;
import com.sha.voice.dto.TranscriptionResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

@Service
@RequiredArgsConstructor
public class VoiceService {

    private final FasterWhisperClient fasterWhisperClient;

    public TranscriptionResponse transcribe(MultipartFile audio) {
        return fasterWhisperClient.transcribe(audio);
    }
}
