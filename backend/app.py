import os
import time
import boto3
import traceback
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

S3_BUCKET = os.getenv("S3_BUCKET")
S3_REGION = os.getenv("S3_REGION")
AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_KEY")

s3 = boto3.client("s3",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=S3_REGION)

textract = boto3.client("textract",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=S3_REGION)

comprehend = boto3.client("comprehend",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=S3_REGION)

@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    try:
        s3.upload_fileobj(file, S3_BUCKET, file.filename)
        file_url = f"https://{S3_BUCKET}.s3.{S3_REGION}.amazonaws.com/{file.filename}"

        response = textract.start_document_text_detection(
            DocumentLocation={"S3Object": {"Bucket": S3_BUCKET, "Name": file.filename}}
        )

        job_id = response["JobId"]

        while True:
            result = textract.get_document_text_detection(JobId=job_id)
            if result["JobStatus"] in ["SUCCEEDED", "FAILED"]:
                break
            time.sleep(5)

        if result["JobStatus"] == "FAILED":
            return jsonify({"error": "Textract failed"}), 500

        text = ""
        for block in result["Blocks"]:
            if block["BlockType"] == "LINE":
                text += block["Text"] + "\n"

        sentiment = comprehend.detect_sentiment(Text=text, LanguageCode="en")["Sentiment"]

        phrases = comprehend.detect_key_phrases(Text=text, LanguageCode="en")
        key_phrases = [p["Text"] for p in phrases["KeyPhrases"]]

        entities_raw = comprehend.detect_entities(Text=text, LanguageCode="en")
        entities = {}
        for e in entities_raw["Entities"]:
            entities.setdefault(e["Type"], []).append(e["Text"])

        return jsonify({
            "file_url": file_url,
            "text": text,
            "sentiment": sentiment,
            "key_phrases": key_phrases,
            "entities": entities
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)