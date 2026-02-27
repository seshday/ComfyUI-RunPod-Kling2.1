import time
import requests
import base64
import numpy as np
from PIL import Image
from io import BytesIO
import os
import folder_paths
from datetime import datetime


class RunPodKlingI2V:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "prompt": ("STRING", {"multiline": True, "default": "A majestic magic dragon..."}),
                "api_key": ("STRING", {"default": "YOUR_API_KEY"}),
                "guidance_scale": ("FLOAT", {"default": 0.5, "min": 0.1, "max": 10.0, "step": 0.1}),
                "duration": (["5", "10"], {"default": "5"}),
                "enable_safety_checker": ("BOOLEAN", {"default": True}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("video_url",)
    FUNCTION = "generate_video"
    CATEGORY = "RunPod API"

    def generate_video(self, image, prompt, api_key, guidance_scale, duration, enable_safety_checker):
        print(f"Starting RunPod Kling Video Generation ({duration} seconds)...")

        # 1. Convert ComfyUI Image Tensor to Base64 String
        i = 255. * image[0].cpu().numpy()
        img = Image.fromarray(np.clip(i, 0, 255).astype(np.uint8))
        buffered = BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        base64_image = f"data:image/png;base64,{img_str}"

        # 2. Setup the Initial Request
        url = "https://api.runpod.ai/v2/kling-v2-1-i2v-pro/run"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

        # 3. Map inputs directly to the payload
        payload = {
            "input": {
                "prompt": prompt,
                "image": base64_image,
                "negative_prompt": "",
                "guidance_scale": guidance_scale,
                "duration": int(duration),
                "enable_safety_checker": enable_safety_checker
            }
        }

        # 4. Send Request to start the job
        response = requests.post(url, headers=headers, json=payload)
        response_data = response.json()

        if "id" not in response_data:
            raise Exception(f"RunPod API Error: {response_data}")

        job_id = response_data["id"]
        print(f"Job submitted successfully. Job ID: {job_id}")

        # 5. Poll RunPod for the job status
        status_url = f"https://api.runpod.ai/v2/kling-v2-1-i2v-pro/status/{job_id}"

        while True:
            time.sleep(10)
            status_res = requests.get(status_url, headers=headers).json()
            status = status_res.get("status")
            print(f"Job Status: {status}")

            if status == "COMPLETED":
                output = status_res.get("output", {})
                video_url = output.get("video_url", str(output))
                print("Generation complete! Downloading video...")

                output_dir = folder_paths.get_output_directory()
                timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

                # --- NEW DOWNLOAD SYSTEM ---
                video_filename = f"Kling_{timestamp}.mp4"
                video_filepath = os.path.join(output_dir, video_filename)

                try:
                    # Fetch the video file from the URL
                    vid_response = requests.get(video_url)
                    vid_response.raise_for_status()  # Check for download errors

                    # Write the binary data to an .mp4 file
                    with open(video_filepath, "wb") as f:
                        f.write(vid_response.content)
                    print(f"Video successfully saved to: {video_filepath}")
                except Exception as e:
                    print(f"Error downloading the video file: {e}")
                # ---------------------------

                # Keep logging the history to the text file
                log_path = os.path.join(output_dir, "kling_runpod_history.txt")
                clean_prompt = prompt.replace('\n', ' ')
                with open(log_path, "a", encoding="utf-8") as f:
                    f.write(f"[{timestamp}] File: {video_filename} | URL: {video_url} | Prompt: {clean_prompt}\n")

                return (video_url,)

            elif status in ["FAILED", "CANCELLED"]:
                raise Exception(f"RunPod Job failed or was cancelled: {status_res}")


# Node registration mapping
NODE_CLASS_MAPPINGS = {
    "RunPodKlingI2V": RunPodKlingI2V
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RunPodKlingI2V": "Kling 2.1 I2V (RunPod)"
}