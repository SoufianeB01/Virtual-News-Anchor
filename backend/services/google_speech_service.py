import time
from functools import lru_cache
from google.cloud import texttospeech
from services.speech_service import spreektekst


TAAL = "nl-NL"
STEM = "nl-NL-Chirp3-HD-Alnilam"
SAMPLE_RATE = 24000


@lru_cache(maxsize=1)
def google_client():
    """Hergebruikt de verbinding met Google Cloud."""
    return texttospeech.TextToSpeechClient()


def stream_audio(teksten):
    """Genereert spraak en levert PCM-audiofragmenten direct op."""

    config = texttospeech.StreamingSynthesizeConfig(
        voice=texttospeech.VoiceSelectionParams(
            language_code=TAAL,
            name=STEM,
        ),
        streaming_audio_config=texttospeech.StreamingAudioConfig(
            audio_encoding=texttospeech.AudioEncoding.PCM,
            sample_rate_hertz=SAMPLE_RATE,
        ),
    )

    def requests():
        yield texttospeech.StreamingSynthesizeRequest(
            streaming_config=config
        )

        for tekst in teksten:
            tekst = spreektekst(tekst)

            if tekst.strip():
                yield texttospeech.StreamingSynthesizeRequest(
                    input=texttospeech.StreamingSynthesisInput(
                        text=tekst
                    )
                )

    start = time.perf_counter()
    eerste_fragment = True

    responses = google_client().streaming_synthesize(
        requests()
    )

    for response in responses:
        if not response.audio_content:
            continue

        if eerste_fragment:
            print(
                f"[Google TTS] Eerste audiofragment: "
                f"{time.perf_counter() - start:.2f}s"
            )
            eerste_fragment = False

        yield response.audio_content

    print(
        f"[Google TTS] Stream voltooid: "
        f"{time.perf_counter() - start:.2f}s"
    )
