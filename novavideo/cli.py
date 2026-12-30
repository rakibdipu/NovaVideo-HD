import argparse
import asyncio
import os
import sys
import uvicorn
from novavideo.core.pipeline import VideoPipeline
from novavideo.config import VISUAL_STYLES, BGM_STYLES, SUBTITLE_STYLES, DURATION_MODES

def main():
    parser = argparse.ArgumentParser(description="NovaVideo Studio HD — Autonomous AI Video Generator")
    parser.add_argument("--serve", action="store_true", help="Launch the Web Studio UI")
    parser.add_argument("--host", default="0.0.0.0", help="Web server host (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=7860, help="Web server port (default: 7860)")

    parser.add_argument("--topic", default="", help="Video topic / prompt")
    parser.add_argument("--script", default="", help="Custom script text or path to script file")
    parser.add_argument("--lang", default="bn", choices=["bn", "en"], help="Language: 'bn' (Bengali) or 'en' (English)")
    parser.add_argument("--voice", default="bn-BD-PradeepNeural", help="Neural voice name")
    parser.add_argument("--ratio", default="9:16", choices=["9:16", "16:9", "1:1"], help="Aspect ratio")

    # Duration: reel (30-60s) or long (2-3 min)
    parser.add_argument("--duration", default="reel", choices=["reel", "short", "long", "teaser"],
                        help="Video duration format: 'reel' (30-60s), 'long' (2-3 min), 'teaser' (15-25s)")

    # 10 Visual Styles
    parser.add_argument("--visual-style", default="cinematic",
                        choices=list(VISUAL_STYLES.keys()),
                        help="Visual style: cinematic, anime, cyberpunk, 3d_render, vintage_retro, documentary, comic_popart, watercolor_art, dark_fantasy_horror, minimalist_vector")

    # 7 Subtitle Styles
    parser.add_argument("--sub-style", default="hormozi_yellow",
                        choices=list(SUBTITLE_STYLES.keys()),
                        help="Subtitle typography: hormozi_yellow, cyberpunk_cyan, clean_white, fire_coral, neon_green, sunset_lavender, boxed_contrast")

    # 6 BGM Music Styles
    parser.add_argument("--bgm-style", default="ambient_cinematic",
                        choices=list(BGM_STYLES.keys()),
                        help="Audio soundtrack: ambient_cinematic, synthwave_cyber, lofi_chill, epic_heroic, suspense_mystery, serene_nature")

    # Custom Images Directory
    parser.add_argument("--images-dir", default=None, help="Path to directory containing custom images for scenes")

    parser.add_argument("--no-subs", action="store_true", help="Disable burned subtitles")
    parser.add_argument("--no-bgm", action="store_true", help="Disable background music")
    parser.add_argument("--offline", action="store_true", help="Use procedural visuals / local stock instead of AI fetch")

    args = parser.parse_args()

    if args.serve or (len(sys.argv) == 1):
        print(f"\n🚀 Launching NovaVideo Studio HD v2.0 on http://localhost:{args.port} ...")
        uvicorn.run("novavideo.web.server:app", host=args.host, port=args.port, reload=False)
        return

    # CLI Generation Mode
    topic = args.topic
    custom_script = args.script

    # If script argument is a file path, read its content; otherwise treat it as raw text
    if custom_script and os.path.isfile(custom_script):
        with open(custom_script, "r", encoding="utf-8") as f:
            custom_script = f.read()

    if not topic and not custom_script:
        if args.lang == "bn":
            topic = "The Most Mysterious Black Holes in the Universe"
        else:
            topic = "The Most Terrifying Place in the Universe"

    duration_label = "2-3 Minutes (Long-form)" if args.duration == "long" else "30-60s (Reel / Short)"

    print(f"\n==========================================")
    print(f"🎬 NovaVideo Studio HD v2.0 — Rendering Pipeline")
    print(f"==========================================")
    print(f"Topic: {topic}")
    print(f"Format: {duration_label} ({args.duration}) | Ratio: {args.ratio}")
    print(f"Visual Style: {args.visual_style} | BGM Mood: {args.bgm_style}")
    print(f"Language: {args.lang} | Voice: {args.voice}")
    print(f"Subtitle Style: {args.sub_style} (Enabled: {not args.no_subs})")
    print(f"Custom Images Dir: {args.images_dir or 'None (Auto AI + Web Stock)'}")
    print(f"==========================================\n")

    result = asyncio.run(
        VideoPipeline.generate_video(
            topic=topic,
            custom_script=custom_script,
            language=args.lang,
            voice=args.voice,
            aspect_ratio=args.ratio,
            target_duration=args.duration,
            visual_style=args.visual_style,
            subtitle_style=args.sub_style,
            bgm_style=args.bgm_style,
            enable_subtitles=not args.no_subs,
            enable_bgm=not args.no_bgm,
            use_ai_visuals=not args.offline,
            custom_images_dir=args.images_dir
        )
    )

    print("\n✅ Video Generation Successful!")
    print(f"📁 Master File: {result['video_path']}")
    print(f"⏱️ Duration: {result['duration']}s | Resolution: {result['resolution']}")
    print(f"🎭 Scenes: {result['num_scenes']} | Style: {result['visual_style']} | Soundtrack: {result['bgm_style']}")

if __name__ == "__main__":
    main()
