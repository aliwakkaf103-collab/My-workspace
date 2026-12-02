import React, { useCallback, useEffect, useRef, useState } from "react";
import { IconMic, IconStop } from "../components/icons";
import { useI18n } from "../i18n/I18nContext";
import { pickRecorderMime, transcribeAudio, voiceInputSupported } from "./voiceApi";

type Phase = "idle" | "recording" | "transcribing";

/**
 * Mic button for the chat composer. Press to start recording, press again to
 * stop; the clip goes to /chat/transcribe and the Arabic text lands in the
 * composer for review before sending (the app's established pattern).
 * Renders nothing when voice input is unsupported (no mic, insecure context).
 */
export function VoiceRecorderButton({
  disabled,
  onText,
  onError,
}: {
  disabled?: boolean;
  onText: (text: string) => void;
  onError?: (message: string) => void;
}) {
  const { t } = useI18n();
  const [supported] = useState(() => voiceInputSupported());
  const [phase, setPhase] = useState<Phase>("idle");
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<BlobPart[]>([]);
  const streamRef = useRef<MediaStream | null>(null);

  const stopTracks = useCallback(() => {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
  }, []);

  useEffect(() => stopTracks, [stopTracks]);

  const stop = useCallback(() => {
    const recorder = recorderRef.current;
    if (recorder && recorder.state !== "inactive") recorder.stop();
  }, []);

  const start = useCallback(async () => {
    const mime = pickRecorderMime();
    if (!mime) return;
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      chunksRef.current = [];
      const recorder = new MediaRecorder(stream, { mimeType: mime });
      recorderRef.current = recorder;
      recorder.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) chunksRef.current.push(e.data);
      };
      recorder.onstop = async () => {
        stopTracks();
        const blob = new Blob(chunksRef.current, { type: mime });
        chunksRef.current = [];
        if (blob.size === 0) {
          setPhase("idle");
          return;
        }
        setPhase("transcribing");
        try {
          const text = await transcribeAudio(blob);
          if (text) onText(text);
        } catch (err) {
          onError?.(err instanceof Error ? err.message : String(err));
        } finally {
          setPhase("idle");
        }
      };
      // A 250ms timeslice guarantees dataavailable events even on engines
      // that otherwise emit nothing until long after stop().
      recorder.start(250);
      setPhase("recording");
    } catch (err) {
      stopTracks();
      setPhase("idle");
      onError?.(err instanceof Error ? err.message : String(err));
    }
  }, [onError, onText, stopTracks]);

  if (!supported) return null;

  const busy = phase !== "idle";
  return (
    <button
      type="button"
      className={`voice-mic-btn${phase === "recording" ? " voice-mic-recording" : ""}`}
      aria-label={phase === "recording" ? t("voiceStop") : phase === "transcribing" ? t("voiceTranscribing") : t("voiceRecord")}
      aria-pressed={phase === "recording"}
      disabled={disabled || phase === "transcribing"}
      onClick={() => (phase === "recording" ? stop() : void start())}
      title={phase === "recording" ? t("voiceStop") : t("voiceRecord")}
    >
      {phase === "transcribing" ? <span className="voice-spinner" aria-hidden>…</span> : phase === "recording" ? <IconStop width={18} height={18} /> : <IconMic width={18} height={18} />}
      {busy && <span className="sr-only">{phase === "recording" ? t("voiceStop") : t("voiceTranscribing")}</span>}
    </button>
  );
}
