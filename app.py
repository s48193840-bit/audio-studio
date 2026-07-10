from flask import Flask, render_template, request
from openai import OpenAI
import os

app = Flask(__name__)


api_key = open("API_KEY.txt", "r").read().strip()
client = OpenAI(api_key=api_key)


transcript_text = ""
translated_text = ""

@app.route("/")
def home():
    return render_template("index.html")




@app.route("/audio_to_text", methods=["POST"])
def audio_to_text():

    global transcript_text

    audio_file = request.files["audio_file"]

    filename = audio_file.filename
    extension = os.path.splitext(filename)[1]

    if extension == "":
        extension = ".webm"

    temp_path = f"temp_audio{extension}"

    audio_file.save(temp_path)

    with open(temp_path, "rb") as file:

        transcription = client.audio.transcriptions.create(
            model="whisper-1",
            file=file
        )

    transcript_text = transcription.text

    os.remove(temp_path)

    return render_template(
        "index.html",
        transcript_text=transcript_text
    )


@app.route("/translate", methods=["POST"])
def translate():

    global transcript_text
    global translated_text

    language = request.form["language"]

    language_map = {
        "hi": "Hindi",
        "te": "Telugu",
        "es": "Spanish",
        "de": "German",
        "fr": "French",
        "ja": "Japanese",
        "zh": "Chinese"
    }

    target_language = language_map.get(language, "Hindi")

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "system",
                "content": f"Translate the following text into {target_language}."
            },
            {
                "role": "user",
                "content": transcript_text
            }
        ]
    )

    translated_text = response.choices[0].message.content

    return render_template(
        "index.html",
        transcript_text=transcript_text,
        translated_text=translated_text,
        language=language
    )


@app.route("/generate_audio", methods=["POST"])
def generate_audio():

    global transcript_text
    global translated_text

    language = request.form["language"]

    audio_file_name = "generated_audio.mp3"

    response = client.audio.speech.create(
        model="tts-1",
        voice="alloy",
        input=translated_text
    )

    response.stream_to_file(f"static/{audio_file_name}")

    return render_template(
        "index.html",
        transcript_text=transcript_text,
        translated_text=translated_text,
        language=language,
        audio_file=audio_file_name
    )


if __name__ == "__main__":
    app.run(debug=True)