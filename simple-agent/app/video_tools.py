import base64
import time
from google import genai
from google.cloud import storage
from google.genai import types
from google.adk.tools import ToolContext

PROJECT_ID = "qwiklabs-gcp-03-cc5fb095adb6"
GCS_BUCKET_NAME = "traderpro-charts-cc5fb095adb6"


def generate_domain_video(prompt: str, tool_context: ToolContext = None) -> str:
    """Generate a short trading market breakdown, animated chart, or stock video for TraderPro using Google's Omni model (gemini-omni-flash-preview) in the global region.

    Args:
        prompt: Description of the market video, animated stock breakout, or technical breakdown to generate.
        tool_context: ADK ToolContext provided automatically by the runner to save artifacts.

    Returns:
        The public Cloud Storage HTTPS URL of the generated video.
    """
    try:
        # Initialize GenAI Client for global region on Vertex AI
        client = genai.Client(
            vertexai=True,
            project=PROJECT_ID,
            location="global",
        )

        interaction = client.interactions.create(
            model="gemini-omni-flash-preview",
            input=f"Generate a short 3-second animated video: {prompt}",
        )

        if not interaction.output_video or not interaction.output_video.data:
            return "Error: Video generation model (gemini-omni-flash-preview) returned no video content."

        raw_data = interaction.output_video.data
        if isinstance(raw_data, str):
            video_bytes = base64.b64decode(raw_data)
        else:
            video_bytes = raw_data

        mime_type = interaction.output_video.mime_type or "video/mp4"
        timestamp = int(time.time())
        filename = f"traderpro_video_{timestamp}.mp4"

        # 1. Save artifact for Playground Artifacts Panel if tool_context is provided
        if tool_context is not None:
            artifact_part = types.Part.from_bytes(
                data=video_bytes,
                mime_type=mime_type,
            )
            tool_context.save_artifact(filename=filename, artifact=artifact_part)

        # 2. Upload video bytes directly to public GCS bucket (no local file written)
        storage_client = storage.Client(project=PROJECT_ID)
        bucket = storage_client.bucket(GCS_BUCKET_NAME)
        gcs_blob_name = f"domain_videos/{filename}"
        blob = bucket.blob(gcs_blob_name)

        blob.upload_from_string(video_bytes, content_type=mime_type)

        public_url = f"https://storage.googleapis.com/{GCS_BUCKET_NAME}/{gcs_blob_name}"
        return f"Successfully generated market video! Public GCS URL: {public_url}"

    except Exception as e:
        return f"Error generating domain video: {str(e)}"
