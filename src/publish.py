import os, json, time, requests
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def env(name, default=None):
    value = os.getenv(name, default)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value

def main():
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    metadata = json.loads((ROOT / "output" / f"{day}.json").read_text())
    token = env("IG_ACCESS_TOKEN")
    ig_id = env("IG_USER_ID")
    version = env("META_API_VERSION", "v25.0")
    base = f"https://graph.instagram.com/{version}"

    create = requests.post(
        f"{base}/{ig_id}/media",
        data={
            "media_type": "REELS",
            "video_url": metadata["video_url"],
            "caption": metadata["caption"],
            "share_to_feed": "true",
            "access_token": token,
        }, timeout=60
    )
    create.raise_for_status()
    container_id = create.json()["id"]

    for _ in range(30):
        status = requests.get(
            f"{base}/{container_id}",
            params={"fields": "status_code", "access_token": token}, timeout=30
        )
        status.raise_for_status()
        code = status.json().get("status_code")
        if code == "FINISHED":
            break
        if code == "ERROR":
            raise RuntimeError("Instagram reported media processing ERROR")
        time.sleep(10)
    else:
        raise TimeoutError("Instagram media container did not finish processing")

    publish = requests.post(
        f"{base}/{ig_id}/media_publish",
        data={"creation_id": container_id, "access_token": token}, timeout=60
    )
    publish.raise_for_status()
    print("Published Reel:", json.dumps(publish.json()))

if __name__ == "__main__":
    main()
