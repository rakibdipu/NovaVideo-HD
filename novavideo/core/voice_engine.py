import asyncio
import re
from pathlib import Path
from typing import Dict, Any, List
import edge_tts
from mutagen.mp3 import MP3

class VoiceEngine:
    """Free Neural Speech Synthesis with Word/Sentence Boundary Alignment."""

    @staticmethod
    async def synthesize(
        text: str,
        voice: str = "bn-BD-PradeepNeural",
        output_path: Path = None,
        rate: str = "+0%",
        pitch: str = "+0Hz"
    ) -> Dict[str, Any]:
        """
        Synthesizes text into high-quality neural speech and extracts timestamps.
        """
        if output_path is None:
            raise ValueError("output_path must be specified")

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
        
        cues = []
        with open(output_path, "wb") as audio_file:
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    audio_file.write(chunk["data"])
                elif chunk["type"] == "SentenceBoundary":
                    # offset and duration are in 100ns ticks
                    start_sec = chunk["offset"] / 10_000_000.0
                    duration_sec = chunk["duration"] / 10_000_000.0
                    end_sec = start_sec + duration_sec
                    sentence_text = chunk.get("text", "").strip()
                    cues.append({
                        "start": start_sec,
                        "end": end_sec,
                        "duration": duration_sec,
                        "text": sentence_text
                    })

        # Calculate exact audio duration using mutagen
        audio = MP3(str(output_path))
        total_duration = audio.info.length

        # If cues are empty (fallback), create single cue spanning the whole duration
        if not cues:
            cues.append({
                "start": 0.0,
                "end": total_duration,
                "duration": total_duration,
                "text": text
            })

        # Refine cues into punchy subtitle blocks (2-5 words each)
        refined_cues = VoiceEngine._chunk_subtitles(cues)

        return {
            "audio_path": str(output_path),
            "duration": total_duration,
            "cues": refined_cues
        }

    @staticmethod
    def _chunk_subtitles(raw_cues: list) -> list:
        """
        Splits long sentences into rhythmic subtitle bursts for TikTok/Shorts pacing.
        Bug 11 Fix: Bengali words are naturally longer; use char-count threshold (≤40 chars)
        alongside word-count (≤5 words) to decide whether chunking is needed.
        """
        refined = []
        for cue in raw_cues:
            text = cue["text"].strip()
            words = text.split()
            # Keep short-enough cues as-is (by word count OR total character length)
            if len(words) <= 5 or len(text) <= 40:
                refined.append(cue)
                continue

            # Break into chunks of ≤4 words each
            chunk_size = 4
            num_chunks = max(1, (len(words) + chunk_size - 1) // chunk_size)
            total_duration = cue["end"] - cue["start"]
            time_per_chunk = total_duration / num_chunks

            for idx in range(num_chunks):
                chunk_words = words[idx * chunk_size: (idx + 1) * chunk_size]
                chunk_text = " ".join(chunk_words)
                c_start = cue["start"] + idx * time_per_chunk
                c_end = c_start + time_per_chunk
                refined.append(
                    {
                        "start": round(c_start, 2),
                        "end": round(c_end, 2),
                        "duration": round(time_per_chunk, 2),
                        "text": chunk_text,
                    }
                )
        return refined
