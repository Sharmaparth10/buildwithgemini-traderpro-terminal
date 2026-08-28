import time
from google import genai
from google.cloud import storage
from google.genai import types
from google.adk.tools import ToolContext

PROJECT_ID = "qwiklabs-gcp-03-cc5fb095adb6"
GCS_BUCKET_NAME = "traderpro-charts-cc5fb095adb6"


def generate_domain_image(prompt: str, tool_context: ToolContext = None) -> str:
    """Generate a high-quality trading setup, market infographic, or technical analysis image for TraderPro.

    Args:
        prompt: Description of the market visualization, trading infographic, or setup diagram to generate.
        tool_context: ADK ToolContext provided automatically by the runner to save artifacts.

    Returns:
        The public Cloud Storage HTTPS URL of the generated image.
    """
    try:
        # Initialize GenAI Client for global region on Vertex AI
        client = genai.Client(
            vertexai=True,
            project=PROJECT_ID,
            location="global",
        )

        response = client.models.generate_content(
            model="gemini-3.1-flash-lite-image",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
            ),
        )

        if not response.candidates or not response.candidates[0].content.parts:
            return "Error: Image generation model returned no image content."

        part = response.candidates[0].content.parts[0]
        if not part.inline_data or not part.inline_data.data:
            return "Error: Image inline data missing from response."

        image_bytes = part.inline_data.data
        mime_type = part.inline_data.mime_type or "image/jpeg"
        extension = "png" if "png" in mime_type else "jpg"

        timestamp = int(time.time())
        filename = f"traderpro_image_{timestamp}.{extension}"

        # 1. Save artifact for Playground Artifacts Panel if tool_context is provided
        if tool_context is not None:
            artifact_part = types.Part.from_bytes(
                data=image_bytes,
                mime_type=mime_type,
            )
            tool_context.save_artifact(filename=filename, artifact=artifact_part)

        # 2. Upload image bytes directly to public GCS bucket (no local file on disk)
        storage_client = storage.Client(project=PROJECT_ID)
        bucket = storage_client.bucket(GCS_BUCKET_NAME)
        gcs_blob_name = f"domain_images/{filename}"
        blob = bucket.blob(gcs_blob_name)

        blob.upload_from_string(image_bytes, content_type=mime_type)

        public_url = f"https://storage.googleapis.com/{GCS_BUCKET_NAME}/{gcs_blob_name}"
        return f"Successfully generated market image! Public GCS URL: {public_url}"

    except Exception as e:
        return f"Error generating domain image: {str(e)}"
