
import time
import wave
from google.cloud import texttospeech


client = texttospeech.TextToSpeechClient()

config = texttospeech.StreamingSynthesizeConfig(
    voice=texttospeech.VoiceSelectionParams(
        language_code="nl-NL",
        name="nl-NL-Chirp3-HD-Alnilam",
    ),
    streaming_audio_config=texttospeech.StreamingAudioConfig(
        audio_encoding=texttospeech.AudioEncoding.PCM,
        sample_rate_hertz=24000,
    ),
)


def requests():
    yield texttospeech.StreamingSynthesizeRequest(
        streaming_config=config
    )

    zinnen = [
        "Hoi! Ik ben Sam, jouw digitale nieuwslezer.",
        "Samen ontdekken we wat er speelt in de wereld.",
        "Wil je meer weten over een nieuwsbericht?",
        "Stel me gerust een vraag.",
    ]

    for zin in zinnen:
        yield texttospeech.StreamingSynthesizeRequest(
            input=texttospeech.StreamingSynthesisInput(
                text=zin
            )
        )


start = time.perf_counter()
eerste_fragment = True
aantal_fragmenten = 0

print("Streaming gestart...")

responses = client.streaming_synthesize(requests())

with wave.open("alnilam_test.wav", "wb") as audio:
    audio.setnchannels(1)
    audio.setsampwidth(2)
    audio.setframerate(24000)

    for response in responses:
        if not response.audio_content:
            continue

        aantal_fragmenten += 1

        if eerste_fragment:
            print(
                f"Eerste audiofragment: "
                f"{time.perf_counter() - start:.2f} seconden"
            )
            eerste_fragment = False

        audio.writeframes(response.audio_content)

print(f"Totale tijd: {time.perf_counter() - start:.2f} seconden")
print(f"Aantal audiofragmenten: {aantal_fragmenten}")
print("Audio opgeslagen in alnilam_test.wav")
