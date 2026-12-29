"""
Smart Multi-Category & Multi-Duration Script Generator for NovaVideo Studio HD.
Supports:
1. Short / Reel format (30-60 sec, 6-8 scenes, viral pacing)
2. Long-form Video format (2-3 minutes, 16-22 scenes, deep narrative chapters)
3. Teaser format (15-25 sec, 3-4 scenes)
4. Arbitrary custom scripts (sentence/paragraph splitting into unlimited scenes)
5. Visual Style injection (cinematic, anime, cyberpunk, 3d_render, etc.)
"""
import random
import re
from typing import Any, Dict, List, Optional
from novavideo.config import VISUAL_STYLES

# Camera motions cycle for dynamic viewing
MOTIONS = ["zoom_in", "pan_right", "zoom_out", "pan_left"]

# ─────────────────────────────────────────────────────────────────────────────
# Scene Builder Helpers
# ─────────────────────────────────────────────────────────────────────────────
def _build_scenes(narrations: List[str], visual_prompts: List[str], visual_style: str = "cinematic") -> List[Dict[str, Any]]:
    scenes = []
    style_info = VISUAL_STYLES.get(visual_style, VISUAL_STYLES["cinematic"])
    style_booster = style_info.get("prompt_booster", "cinematic 8k masterpiece")

    for i, (narr, v_prompt) in enumerate(zip(narrations, visual_prompts)):
        enhanced_v = f"{v_prompt}, {style_booster}"
        scenes.append({
            "narration": narr,
            "visual_prompt": enhanced_v,
            "camera_motion": MOTIONS[i % len(MOTIONS)]
        })
    return scenes


# ─────────────────────────────────────────────────────────────────────────────
# Narrative Script Templates (Both Short/Reel & Long-Form 2-3 min)
# ─────────────────────────────────────────────────────────────────────────────

def _generate_space(topic: str, lang: str, is_long: bool, visual_style: str) -> tuple:
    if lang == "bn":
        title = f"{topic}: মহাবিশ্বের সবচেয়ে গভীর ও গা শিউরে ওঠা রহস্য" if is_long else f"{topic}-এর অজানা মহাজাগতিক সত্য"
        if is_long:
            # 18 scenes for 2-3 minute comprehensive deep dive
            narrations = [
                f"আপনি কি জানেন মহাবিশ্বে এমন এক অন্ধকার দানব লুকিয়ে আছে যা আমাদের সব পদার্থবিজ্ঞানকে অচল করে দেয়?",
                f"কল্পনা করুন এমন এক জায়গা, যেখানে সময় থেমে যায় এবং আলো পর্যন্ত কখনো ফিরে আসতে পারে না।",
                f"বিজ্ঞানীরা শতাব্দীর পর শতাব্দী ধরে মহাকাশের দিকে তাকিয়ে কেবল প্রশ্নই খুঁজে পেয়েছেন, যার উত্তর ছিল অজানা।",
                f"১৯১৫ সালে অ্যালবার্ট আইনস্টাইনের আপেক্ষিকতার সাধারণ তত্ত্ব প্রথম এই মহাজাগতিক রাক্ষসদের উপস্থিতির পূর্বাভাস দেয়।",
                f"তখন অনেকেই ভেবেছিলেন এটি কেবল গণিতের খেলা, বাস্তবে এমন ভয়ঙ্কর কিছুর অস্তিত্ব থাকা অসম্ভব।",
                f"কিন্তু আধুনিক জ্যোতির্বিজ্ঞানের শক্তিশালী রেডিও টেলিস্কোপ আমাদের চোখের সামনে তুলে এনেছে সেই চরম সত্য।",
                f"টন সিক্স ওয়ান এইট নামক সুপারম্যাসিভ ব্ল্যাকহোলটির ভর আমাদের সূর্যের চেয়ে ৬৬ বিলিয়ন গুণ বেশি!",
                f"এর গ্র্যাভিটেশনাল রেডিয়াস এত অবিশ্বাস্য যে আমাদের সৌরজগতের সব গ্রহকে এর ভেতর ১১ বার সাজিয়ে রাখা যাবে।",
                f"এর কেন্দ্রের ইভেন্ট হরাইজনের কাছে স্থান এবং কাল এতটাই বিকৃত যে সেখানে ভবিষ্যতের সমস্ত পথ কেবল কেন্দ্রের দিকেই যায়।",
                f"একে ঘিরে থাকা অ্যাক্রিশন ডিস্কের তাপমাত্রা কোটি কোটি ডিগ্রি সেলসিয়াসে পৌঁছে, যা ট্রিলিয়ন ট্রিলিয়ন ওয়াট উজ্জ্বলতা ছড়ায়।",
                f"এই প্রবল ঘূর্ণনের ফলে আলোর কাছাকাছি গতিতে প্লাজমা জেট মহাবিশ্বের কোটি কোটি আলোকবর্ষ দূরে ছুঁড়ে দেওয়া হয়।",
                f"বিজ্ঞানীরা যখন প্রথম ২০১৯ সালে ইভেন্ট হরাইজন টেলিস্কোপ দিয়ে ছবি তোলেন, পুরো পৃথিবী চমকে উঠেছিল।",
                f"যদি কোনো নক্ষত্র এর সীমানার কাছে আসে, প্রচণ্ড জোয়ারের বল তাকে নুডলসের মতো ছিঁড়ে ধ্বংস করে দেয়।",
                f"পদার্থবিজ্ঞানীরা একে বলেন 'স্প্যাগেটিফিকেশন', যেখানে পরমাণু পর্যন্ত তার অস্তিত্ব টিকিয়ে রাখতে পারে না।",
                f"তাহলে প্রশ্ন জাগে — ব্ল্যাকহোলের ভেতরে সিঙ্গুলারিটিতে গেলে তথ্যের কী পরিণতি ঘটে? এটি বিজ্ঞানের অন্যতম বড় রহস্য।",
                f"স্টিফেন হকিং প্রমাণ করেছিলেন যে হকিং রেডিয়েশনের মাধ্যমে কোটি কোটি বছর পর এরা ধীরে ধীরে বাষ্পীভূত হতে পারে।",
                f"মহাবিশ্বের কোটি কোটি গ্যালাক্সির ঠিক কেন্দ্রবিন্দুতে এরা বসে আছে মহাজাগতিক নিয়ন্ত্রক হিসেবে।",
                f"মহাবিশ্বের এই অপার বিশালতার সামনে আমাদের পৃথিবী কেবল ধূলিকণার সমান। আপনি এই মহাজাগতিক রহস্য নিয়ে কী ভাবেন? কমেন্টে জানান এবং আরও জানতে সাবস্ক্রাইব করুন!"
            ]
            v_prompts = [
                f"Deep space void with glowing gravitational distortion vortex, cosmic anomaly, {topic}",
                f"Stunning event horizon with light bending dramatically around black sphere, {topic}",
                f"Ancient astronomer looking through futuristic brass telescope at spiral galaxy, {topic}",
                f"Einstein relativity gravitational curvature equations glowing in space dust, {topic}",
                f"Theoretical physics chalkboard floating in deep stellar nebula, {topic}",
                f"Array of massive radio telescope dishes pointing at the glowing night cosmos, {topic}",
                f"Massive supermassive black hole TON 618 with blinding golden accretion disk, {topic}",
                f"Scale comparison of entire glowing solar system next to immense black hole void, {topic}",
                f"Time-space fabric warping into deep infinite gravitational funnel, {topic}",
                f"Blinding white hot plasma spinning in relativistic accretion disc, {topic}",
                f"Dual relativistic plasma jets blasting across deep purple cosmic nebula, {topic}",
                f"Event Horizon Telescope glowing golden orange ring shadow of black hole, {topic}",
                f"Star being stretched and torn into luminous gas strands by black hole gravity, {topic}",
                f"Spaghettification visual of atoms pulling apart into glowing light fibers, {topic}",
                f"Quantum information paradox glowing geometric equations inside cosmic event horizon, {topic}",
                f"Hawking radiation faint quantum particle glow evaporating from event horizon, {topic}",
                f"Spiral galaxy swirling majestically with brilliant supermassive core, {topic}",
                f"Astronaut floating on edge of universe staring at eternal cosmic vista, {topic}"
            ]
        else:
            # 7 scenes for 35-50 sec viral reel
            narrations = [
                f"আপনি কি জানেন মহাবিশ্বে এমন এক ব্ল্যাকহোল আছে যা আমাদের কল্পনারও অতীত?",
                f"টন সিক্স ওয়ান এইট নামক এই কৃষ্ণগহ্বরটি সূর্যের চেয়ে ৬৬ বিলিয়ন গুণ বেশি ভারী!",
                f"এর ব্যাস এত বিশাল যে আমাদের পুরো সৌরজগত এর ভেতরে ১১ বার অনায়াসে ঢুকে যেতে পারবে।",
                f"এর চারপাশে ঘূর্ণায়মান গ্যাস এত উত্তপ্ত যে এটি পুরো গ্যালাক্সির চেয়েও বেশি উজ্জ্বল আলো ছড়ায়।",
                f"এর ভেতর কোনো কিছু একবার প্রবেশ করলে আলো পর্যন্ত আর কখনো ফিরে আসতে পারে না।",
                f"মহাবিশ্বের এই অনন্ত বিশালতার সামনে আমাদের পৃথিবী কতটা ক্ষুদ্র ধূলিকণা!",
                f"রহস্যময় মহাবিশ্ব সম্পর্কে এমন আরও জানতে এখনই ফলো ও সাবস্ক্রাইব করুন!"
            ]
            v_prompts = [
                f"Cinematic deep space black hole with glowing golden accretion disk, {topic}",
                f"Massive supermassive black hole warping spacetime with gravitational lensing, {topic}",
                f"Entire solar system standing next to gigantic cosmic void scale comparison, {topic}",
                f"Blazing quasar beam shooting across swirling galaxy nebula, {topic}",
                f"Event horizon swallowing light and stars into absolute darkness, {topic}",
                f"Tiny glowing blue Earth floating next to vast cosmic galaxy, {topic}",
                f"Astronaut on alien planet watching glowing spiral galaxy in night sky, {topic}"
            ]
    else:
        title = f"{topic}: The Deepest Mystery of the Universe" if is_long else f"The Shocking Truth About {topic}"
        if is_long:
            narrations = [
                f"Did you know there is a cosmic monster lurking in deep space that defies every law of physics we know?",
                f"Imagine a place where time itself comes to a complete standstill, and not even light can escape.",
                f"For centuries, astronomers looked up at the stars wondering what held the center of galaxies together.",
                f"In 1915, Albert Einstein's general theory of relativity first predicted these cosmic singularities.",
                f"At the time, scientists believed such extreme objects could only exist in theoretical equations.",
                f"Yet today, modern space telescopes have confirmed the terrifying reality across our cosmos.",
                f"TON 618 is a supermassive black hole with a mass equal to sixty-six billion of our suns!",
                f"Its diameter is so unimaginably vast that our entire solar system could fit inside it eleven times over.",
                f"Near its event horizon, the curvature of spacetime is so extreme that every possible future leads inward.",
                f"The surrounding accretion disc spins at near light speed, reaching temperatures of millions of degrees.",
                f"This intense friction powers blinding relativistic jets that shoot across billions of light years.",
                f"In 2019, humanity captured the first direct image of a black hole, making history forever.",
                f"If any wandering star gets too close, tidal gravitational forces rip it apart atom by atom.",
                f"Physicists call this spaghettification — where matter is stretched into ultra-thin streams of plasma.",
                f"What happens to the quantum information trapped at the center remains one of science's greatest enigmas.",
                f"Stephen Hawking discovered that over trillions of years, quantum radiation might slowly evaporate them.",
                f"These titans are not just destroyers — they are the cosmic architects that shape entire galaxies.",
                f"Standing before the vast cosmos, Earth is merely a fragile drop in an infinite ocean. Subscribe for more!"
            ]
            v_prompts = [
                f"Deep cosmic void with glowing gravitational distortion vortex, {topic}",
                f"Event horizon with light bending around black sphere, {topic}",
                f"Astronomer at night looking through vintage brass telescope at galaxy, {topic}",
                f"Einstein relativity equations glowing in space dust and spacetime grid, {topic}",
                f"Theoretical physics chalkboard floating in deep stellar nebula, {topic}",
                f"Array of massive radio telescope dishes pointing at the glowing night cosmos, {topic}",
                f"Supermassive black hole TON 618 with blinding golden accretion disk, {topic}",
                f"Scale comparison of glowing solar system next to immense black hole void, {topic}",
                f"Time-space fabric warping into deep infinite gravitational funnel, {topic}",
                f"White hot plasma spinning in relativistic accretion disc, {topic}",
                f"Dual relativistic plasma jets blasting across deep purple cosmic nebula, {topic}",
                f"Event Horizon Telescope glowing golden orange ring shadow of black hole, {topic}",
                f"Star being torn into luminous gas strands by black hole gravity, {topic}",
                f"Spaghettification visual of matter pulling apart into glowing fibers, {topic}",
                f"Quantum geometric equations floating inside cosmic event horizon, {topic}",
                f"Hawking radiation faint quantum particles evaporating into empty space, {topic}",
                f"Majestic spiral galaxy swirling with brilliant supermassive core, {topic}",
                f"Astronaut floating on edge of universe staring at eternal cosmic vista, {topic}"
            ]
        else:
            narrations = [
                f"Did you know there is a monster in deep space that defies all laws of physics?",
                f"TON 618 is so gargantuan that its mass equals sixty-six billion suns combined!",
                f"Its diameter is so immense that our entire solar system could fit inside it eleven times.",
                f"The gas spinning around it glows brighter than an entire galaxy of stars.",
                f"Once you cross its event horizon, the laws of time and space completely reverse.",
                f"In the cosmic ocean, our entire civilization is just a tiny drop.",
                f"Subscribe and follow for daily deep space mysteries you won't believe!"
            ]
            v_prompts = [
                f"Cinematic 8k supermassive black hole glowing golden accretion disk, {topic}",
                f"Hypnotic glowing quasar blasting relativistic plasma jets across galaxy, {topic}",
                f"Solar system planets glowing orbs next to gigantic cosmic void comparison, {topic}",
                f"Blinding white hot quasar light illuminating cosmic clouds, {topic}",
                f"Gravitational lensing warping stars around dark spherical event horizon, {topic}",
                f"Earth glowing blue marble floating in vast space beside spiral galaxy, {topic}",
                f"Astronaut standing on alien world looking at epic star nebula, {topic}"
            ]

    scenes = _build_scenes(narrations, v_prompts, visual_style)
    return title, scenes


def _generate_tech(topic: str, lang: str, is_long: bool, visual_style: str) -> tuple:
    if lang == "bn":
        title = f"{topic}: এআই বিপ্লব এবং মানবজাতির ভবিষ্যৎ" if is_long else f"{topic}: কৃত্রিম বুদ্ধিমত্তার অবিশ্বাস্য সত্য"
        if is_long:
            narrations = [
                f"কৃত্রিম বুদ্ধিমত্তা কি মানুষের মস্তিষ্ককে পুরোপুরি অতিক্রম করতে চলেছে? এই প্রশ্ন এখন পুরো পৃথিবীকে নাড়া দিচ্ছে।",
                f"কয়েক দশক আগেও যা কল্পবিজ্ঞানের সিনেমার গল্প ছিল, আজ তা আমাদের প্রতিদিনের বাস্তবতায় পরিণত হয়েছে।",
                f"কম্পিউটার বিজ্ঞানের শুরু থেকে মানুষ এমন এক যন্ত্রের স্বপ্ন দেখেছে, যা মানুষের মতোই চিন্তা করতে পারে।",
                f"অ্যালান টুরিং ১৯৫০ সালে প্রথম প্রশ্ন তুলেছিলেন — 'যন্ত্র কি কখনো ভাবতে পারে?'",
                f"আজকের ডিপ লার্নিং এবং নিউরাল নেটওয়ার্ক সেই প্রশ্নের সীমানা মুছে ফেলেছে চিরতরে।",
                f"আজকের আধুনিক এআই মডেলগুলো ট্রিলিয়ন প্যারামিটারের সাহায্যে মানুষের ভাষা ও আবেগ অনুধাবন করছে।",
                f"চিকিৎসাবিজ্ঞানে এআই এখন সবচেয়ে দক্ষ ডাক্তারের চেয়েও দ্রুত ও নিখুঁতভাবে ক্যান্সার শনাক্ত করছে।",
                f"কোডিং, সফটওয়্যার আর্কিটেকচার থেকে শুরু করে বৈজ্ঞানিক আবিষ্কারের গতি শতগুণ বাড়িয়ে দিয়েছে প্রযুক্তি।",
                f"রোবোটিক্স প্রযুক্তির সাথে এআই যুক্ত হয়ে তৈরি করছে হিউম্যানয়েড রোবট, যারা স্বায়ত্তশাসিতভাবে কাজ করতে সক্ষম।",
                f"কারখানা, গুদাম এবং সরবরাহ ব্যবস্থায় কোটি কোটি কাজ এখন রোবোটিক নির্ভুলতায় পরিচালিত হচ্ছে।",
                f"স্বয়ংক্রিয় গাড়ি এবং ড্রোন ট্রাফিকের গতিশীল হিসাব করে যানজট ও দুর্ঘটনার ঝুঁকি শূন্যের কোঠায় নামিয়ে আনছে।",
                f"কিন্তু এই অবিশ্বাস্য অগ্রগতির সাথে সাথে মানবজাতির সামনে এসেছে এক ঐতিহাসিক নৈতিক চ্যালেঞ্জ।",
                f"লক্ষ লক্ষ প্রচলিত চাকরির রূপান্তর কীভাবে ঘটবে? মানুষ ও যন্ত্রের সহাবস্থান কেমন হবে?",
                f"বিশ্বখ্যাত প্রযুক্তিবিদেরা সতর্ক করছেন আর্টিফিশিয়াল জেনারেল ইন্টেলিজেন্স বা এজিআই নিয়ে।",
                f"এজিআই যখন নিজের কোড নিজে উন্নত করার ক্ষমতা অর্জন করবে, তখন শুরু হবে বুদ্ধিমত্তার সুপার-বিস্ফোরণ।",
                f"বিজ্ঞানীরা ইতিমধ্যে নিউরালিংকের মতো ব্রেইন-কম্পিউটার ইন্টারফেস তৈরি করছেন মানুষের সাথে এআই যুক্ত করতে।",
                f"আমরা এমন এক যুগে প্রবেশ করেছি যেখানে কল্পনা আর বাস্তবের মধ্যকার দেয়াল সম্পূর্ণ বিলীন হয়ে গেছে।",
                f"ভবিষ্যতের এই মহাবিপ্লবের জন্য আপনি কতটা প্রস্তুত? কমেন্টে আপনার মতামত জানান এবং সাবস্ক্রাইব করে সাথে থাকুন!"
            ]
            v_prompts = [
                f"Glowing digital neural network mind with synaptic electrical impulses, {topic}",
                f"Sleek cybernetic human head with holographic code floating around, {topic}",
                f"Vintage 1950s mainframe computer transitioning into glowing modern quantum circuits, {topic}",
                f"Alan Turing computing enigma machine glowing with futuristic holographic data, {topic}",
                f"Massive deep learning neural network layers glowing in three dimensions, {topic}",
                f"Holographic AI interface analyzing complex data streams in high tech lab, {topic}",
                f"Medical AI scanning human body visualization with precision diagnostic grids, {topic}",
                f"Futuristic developer writing glowing code that evolves in real-time, {topic}",
                f"Humanoid robot standing in high-tech laboratory with glowing cybernetic eyes, {topic}",
                f"Automated smart factory with robotic arms moving with flawless synchronization, {topic}",
                f"Autonomous electric flying vehicles navigating sleek futuristic smart city, {topic}",
                f"Philosophical scale balancing human brain and glowing quantum processor, {topic}",
                f"Futuristic human workforce collaborating with friendly humanoid robots, {topic}",
                f"Glowing supercomputer mainframe representing Artificial General Intelligence, {topic}",
                f"Infinite feedback loops of evolving code and digital consciousness expanding, {topic}",
                f"Brain computer interface with micro-threads connecting human mind to data grid, {topic}",
                f"Human hand touching cybernetic robot hand with electrical sparks of thought, {topic}",
                f"Futuristic sunrise over high-tech metropolis with digital constellations, {topic}"
            ]
        else:
            narrations = [
                f"কৃত্রিম বুদ্ধিমত্তা কি মানুষের বুদ্ধিমত্তাকে সত্যিই অতিক্রম করতে চলেছে?",
                f"আজকের দিনে এআই শুধু কোডিং বা ভিডিও তৈরি নয়, মানুষের চেয়েও নিখুঁত সিদ্ধান্ত নিতে পারছে।",
                f"চিকিৎসাবিজ্ঞান থেকে শুরু করে মহাকাশ গবেষণা — এআই সবখানে বিপ্লব ঘটিয়ে চলেছে।",
                f"বিজ্ঞানীরা বলছেন, আগামী কয়েক বছরে প্রযুক্তি মানব ইতিহাসের সবচেয়ে বড় রূপান্তর আনবে।",
                f"হিউম্যানয়েড রোবট এবং স্বায়ত্তশাসিত এআই আমাদের প্রাত্যহিক জীবনের অংশ হতে চলেছে।",
                f"আপনি কি ভবিষ্যতের এই অবিশ্বাস্য বিপ্লবের জন্য প্রস্তুত?",
                f"প্রযুক্তির সর্বশেষ আপডেট এবং অজানা তথ্য পেতে এখনই সাবস্ক্রাইব করুন!"
            ]
            v_prompts = [
                f"Futuristic glowing AI humanoid robot neural network mind, {topic}",
                f"High-tech control room with autonomous vehicles and drones flying in city, {topic}",
                f"Medical AI holographic scan of human DNA and neural pathways, {topic}",
                f"Human hand touching glowing digital robotic hand with electrical sparks, {topic}",
                f"Sleek humanoid robot walking gracefully in modern urban environment, {topic}",
                f"Stunning futuristic skyline at sunset with digital constellations, {topic}",
                f"Cyberpunk high tech command center glowing with infinite holograms, {topic}"
            ]
    else:
        title = f"{topic}: The Artificial Intelligence Revolution" if is_long else f"The Truth About {topic} in 2026"
        if is_long:
            narrations = [
                f"Is artificial intelligence about to surpass human intelligence permanently? The world is watching in awe.",
                f"What was once science fiction just decades ago has transformed into our undeniable everyday reality.",
                f"Since the birth of computing, scientists dreamed of building machines that could learn, adapt, and reason.",
                f"In 1950, Alan Turing asked the defining question of our century: 'Can machines truly think?'",
                f"Today, deep neural networks with trillions of parameters are answering that question decisively.",
                f"Modern AI models can now compose symphonies, diagnose rare diseases, and write production software.",
                f"In oncology, diagnostic AI algorithms are detecting micro-tumors months before traditional imaging.",
                f"Scientific research that once took decades of trial and error is now completed in mere hours.",
                f"Combined with advanced robotics, autonomous humanoid robots are entering our factories and homes.",
                f"Logistics networks and global supply chains operate 24/7 with zero-error robotic precision.",
                f"Autonomous vehicles and drones are communicating in real-time, rewriting the future of transportation.",
                f"Yet this rapid transformation raises unprecedented ethical questions for humanity's future.",
                f"How will society adapt as billions of conventional tasks become completely automated?",
                f"Pioneering researchers are preparing for the arrival of Artificial General Intelligence, or AGI.",
                f"Once AGI achieves self-improving recursive intelligence, a technological singularity begins.",
                f"Brain-computer interfaces like Neuralink are working to merge human biological minds with digital speed.",
                f"We stand on the threshold of the most profound evolutionary leap in human civilization.",
                f"Are you ready for what comes next? Share your thoughts below and subscribe for more daily breakthroughs!"
            ]
            v_prompts = [
                f"Glowing digital neural network mind with synaptic electrical impulses, {topic}",
                f"Sleek cybernetic human head with holographic code floating around, {topic}",
                f"Vintage mainframe computer transitioning into glowing quantum circuits, {topic}",
                f"Alan Turing computing enigma machine glowing with holographic data, {topic}",
                f"Deep learning neural network layers glowing in three dimensions, {topic}",
                f"Holographic AI interface analyzing complex data streams in high tech lab, {topic}",
                f"Medical AI scanning human body visualization with precision diagnostic grids, {topic}",
                f"Futuristic developer writing glowing code that evolves in real-time, {topic}",
                f"Humanoid robot standing in high-tech laboratory with glowing eyes, {topic}",
                f"Automated smart factory with robotic arms moving with flawless synchronization, {topic}",
                f"Autonomous electric flying vehicles navigating sleek futuristic smart city, {topic}",
                f"Philosophical scale balancing human brain and glowing quantum processor, {topic}",
                f"Futuristic human workforce collaborating with friendly humanoid robots, {topic}",
                f"Glowing supercomputer mainframe representing Artificial General Intelligence, {topic}",
                f"Infinite feedback loops of evolving code and digital consciousness expanding, {topic}",
                f"Brain computer interface with micro-threads connecting human mind to data grid, {topic}",
                f"Human hand touching cybernetic robot hand with electrical sparks, {topic}",
                f"Futuristic sunrise over high-tech metropolis with digital constellations, {topic}"
            ]
        else:
            narrations = [
                f"Is artificial intelligence about to outsmart humanity? Here is what is happening right now.",
                f"Today, AI isn't just generating code and art — it's making decisions faster than any human.",
                f"From curing incurable diseases to autonomous flight, the pace of change is exponential.",
                f"Researchers predict that the next few years will bring the biggest revolution in human history.",
                f"Humanoid robots are already stepping off the assembly line and into real-world workplaces.",
                f"The question is no longer when it will happen — it is whether you are ready for it.",
                f"Subscribe and follow right now to stay ahead of the AI revolution!"
            ]
            v_prompts = [
                f"Futuristic glowing AI humanoid robot neural network mind, {topic}",
                f"High-tech control room with autonomous vehicles and drones flying in city, {topic}",
                f"Medical AI holographic scan of human DNA and neural pathways, {topic}",
                f"Human hand touching glowing digital robotic hand with electrical sparks, {topic}",
                f"Sleek humanoid robot walking gracefully in modern urban environment, {topic}",
                f"Stunning futuristic skyline at sunset with digital constellations, {topic}",
                f"Cyberpunk high tech command center glowing with infinite holograms, {topic}"
            ]

    scenes = _build_scenes(narrations, v_prompts, visual_style)
    return title, scenes


def _generate_generic_category(
    topic: str,
    category: str,
    lang: str,
    is_long: bool,
    visual_style: str
) -> tuple:
    """General generator for Money, Travel, Health, History, Motivation, Food, and General topics."""
    if lang == "bn":
        if is_long:
            title = f"{topic}: পূর্ণাঙ্গ বিশেষ প্রতিবেদন ও অজানা তথ্য"
            narrations = [
                f"আপনি কি জানেন {topic} নিয়ে এমন কিছু গভীর সত্য আছে যা বেশিরভাগ মানুষের অজানা?",
                f"প্রথম দেখায় এটি সহজ মনে হলেও, এর ভেতরে লুকিয়ে আছে শত বছরের অভিজ্ঞতা ও গোপন রহস্য।",
                f"ঐতিহাসিক ও গবেষকেরা বহু বছর ধরে এই বিষয়টি গভীরভাবে বিশ্লেষণ করে দেখেছেন।",
                f"শুরুর দিকে অনেকেই এটিকে সাধারণ একটি ব্যাপার মনে করেছিলেন, কিন্তু সময়ের সাথে সাথে এর গুরুত্ব স্পষ্ট হয়েছে।",
                f"বিশেষজ্ঞরা বলছেন, সঠিক তথ্য ও কৌশল জানা থাকলে যে কেউ এই বিষয়ে অসাধারণ সাফল্য অর্জন করতে পারে।",
                f"বাস্তব জীবনে এর সুনির্দিষ্ট প্রয়োগ আমাদের প্রতিদিনের চিন্তা ও সিদ্ধান্তকে বদলে দিতে পারে।",
                f"গবেষণায় দেখা গেছে, যারা নিয়মিত এই নীতিগুলো মেনে চলেন তাদের অর্জনের হার অন্যদের চেয়ে ৮০ শতাংশ বেশি।",
                f"আসুন দেখে নেওয়া যাক এর সবচেয়ে গুরুত্বপূর্ণ ধাপগুলো এবং কীভাবে এগুলো কাজ করে।",
                f"প্রথমেই মনে রাখতে হবে ধারাবাহিকতা — কোনো বড় পরিবর্তন একদিনে ঘটে না, এটি প্রতিদিনের চর্চার ফল।",
                f"দ্বিতীয়ত, সঠিক পরিবেশ এবং নির্ভরযোগ্য উৎসের তথ্য নির্বাচন করা অত্যন্ত জরুরি।",
                f"তৃতীয়ত, ভুল থেকে শিক্ষা নিয়ে দ্রুত নিজেকে খাপ খাইয়ে নেওয়ার মানসিকতা তৈরি করা।",
                f"বাস্তব পৃথিবীর শীর্ষ সফল মানুষেরা এই সহজ সূত্রগুলো অত্যন্ত নিষ্ঠার সাথে অনুসরণ করে থাকেন।",
                f"অনেকেই কেবল ফলাফলের দিকে তাকান, কিন্তু আসল সৌন্দর্য নিহিত রয়েছে এই দীর্ঘ যাত্রাপথের মধ্যে।",
                f"বর্তমান ডিজিটাল যুগে তথ্য ও সুযোগের কোনো অভাব নেই, শুধু দরকার সঠিক দিকনির্দেশনা।",
                f"ভুল ধারণার কারণে অনেকেই মাঝপথে থেমে যান, অথচ সাফল্যের দরজা হয়তো আর এক ধাপ দূরেই ছিল।",
                f"আজকের এই যুগে নিজের দক্ষতা এবং জ্ঞান বৃদ্ধি করাই হলো সবচেয়ে নিরাপদ বিনিয়োগ।",
                f"নিজের লক্ষ্য নির্ধারণ করুন, আজই প্রথম পদক্ষেপটি নিন, কারণ শুরু করার সেরা সময় এখনই।",
                f"এই বিষয়ে আপনার নিজস্ব অভিজ্ঞতা কী? কমেন্টে জানান এবং পরবর্তী আকর্ষণীয় ভিডিও পেতে সাবস্ক্রাইব করুন!"
            ]
            v_prompts = [
                f"Cinematic introduction visual establishing mystery and depth of {topic}",
                f"Detailed close-up showing intricate textures and subtle layers of {topic}",
                f"Historical archival exploration visual with warm vintage ambient light, {topic}",
                f"Early origins visualization showing humble beginnings, {topic}",
                f"Expert modern professional demonstration with focused dramatic lighting, {topic}",
                f"Real world application in everyday life, rich vibrant atmosphere, {topic}",
                f"Data visualization and statistics showing dramatic positive growth, {topic}",
                f"Step by step methodology diagram with elegant visual cues, {topic}",
                f"Daily habit and discipline visualization, serene morning golden sunlight, {topic}",
                f"High-quality resources and inspiring organized modern workspace, {topic}",
                f"Overcoming adversity and resilience visual, stormy clouds breaking to sun, {topic}",
                f"Successful individuals celebrating victory on mountain peak, {topic}",
                f"Scenic winding road leading through majestic landscape towards horizon, {topic}",
                f"Digital modern world with interconnected knowledge streams glowing, {topic}",
                f"Key unlocking glowing golden door of opportunity, {topic}",
                f"Growth concept with glowing seeds sprouting into magnificent tree, {topic}",
                f"Determined person stepping forward with confidence into bright future, {topic}",
                f"Epic sunset cinematic panorama celebrating triumph and knowledge, {topic}"
            ]
        else:
            # 7 scenes for Reel
            title = f"{topic}: সেরা টিপস ও অজানা গোপন সত্য"
            narrations = [
                f"আপনি কি {topic} সম্পর্কে এই অবিশ্বাস্য তথ্যটি জানতেন?",
                f"বেশিরভাগ মানুষ এই বিষয়ে একটি মারাত্মক ভুল ধারণা পোষণ করেন।",
                f"বিশেষজ্ঞরা বলছেন, সঠিক পদ্ধতি অনুসরণ করলে ফলাফল শতগুণ বেশি পাওয়া সম্ভব।",
                f"গবেষণায় দেখা গেছে, ছোট ছোট সঠিক পরিবর্তনই সবচেয়ে বড় রূপান্তর নিয়ে আসে।",
                f"আজকের ডিজিটাল যুগে এই কৌশলগুলো জানা থাকলে আপনি অন্যদের চেয়ে কয়েক ধাপ এগিয়ে থাকবেন।",
                f"আজই এই পদ্ধতি প্রয়োগ করে দেখুন এবং নিজের চোখে পরিবর্তন প্রত্যক্ষ করুন!",
                f"ভিডিওটি ভালো লাগলে লাইক দিন এবং এমন আরও তথ্যের জন্য সাবস্ক্রাইব করুন!"
            ]
            v_prompts = [
                f"Eye catching hook visual dramatic close-up of {topic}",
                f"Contrasting comparison visual showing myth vs reality of {topic}",
                f"Expert demonstrating the optimal effective technique of {topic}",
                f"Transformation before and after visual with vivid dynamic lighting, {topic}",
                f"Futuristic advantage visual showing high achievement related to {topic}",
                f"Inspiring person achieving great results and smiling with confidence, {topic}",
                f"Cinematic grand finale visual with golden lighting and subscribed icon, {topic}"
            ]
    else:
        if is_long:
            title = f"{topic}: The Complete In-Depth Investigation"
            narrations = [
                f"Did you know there are profound secrets behind {topic} that most people will never discover?",
                f"On the surface it may seem familiar, but beneath lies centuries of discovery and hidden principles.",
                f"Researchers and historians have spent decades studying this subject to uncover the truth.",
                f"In the beginning, many dismissed it as ordinary, but time has proven its undeniable power.",
                f"Experts now agree that mastering the right strategies can unlock extraordinary results.",
                f"Applying these principles in everyday life completely transforms the way you think and execute.",
                f"Studies demonstrate that individuals who consistently follow these methods succeed at eighty percent higher rates.",
                f"Let's break down the foundational pillars and understand exactly how the mechanism works.",
                f"First is radical consistency — extraordinary transformation is never born overnight, but through daily practice.",
                f"Second is cultivating the right environment and curating high-fidelity, verified information.",
                f"Third is developing adaptive resilience — turning every setback into an accelerated learning loop.",
                f"World-class achievers follow these deceptively simple principles with relentless dedication.",
                f"Most observers only notice the final triumph, but the real magic is forged along the arduous journey.",
                f"In our modern digital landscape, opportunity is infinite for those with the clarity to seize it.",
                f"Countless people quit right before the breakthrough, unaware that success was just one step away.",
                f"Investing in your own knowledge and focused capability remains the highest-yielding asset on Earth.",
                f"Define your vision, take bold action today, because the best time to begin was always right now.",
                f"What has been your experience with this? Leave a comment below and subscribe for daily insights!"
            ]
            v_prompts = [
                f"Cinematic atmospheric opening shot establishing {topic}",
                f"Intricate macro details and rich textures of {topic}",
                f"Historical documents and archival visuals under warm dramatic lighting, {topic}",
                f"Early beginnings visualization showing humble origin, {topic}",
                f"Modern expert demonstrating technique with studio precision, {topic}",
                f"Real world application in everyday life, rich vibrant atmosphere, {topic}",
                f"Data visualization and statistics showing dramatic positive growth, {topic}",
                f"Step by step methodology diagram with elegant visual cues, {topic}",
                f"Daily habit and discipline visualization, serene morning golden sunlight, {topic}",
                f"High-quality resources and inspiring organized modern workspace, {topic}",
                f"Overcoming adversity visual, stormy clouds breaking to golden sun, {topic}",
                f"Successful individuals celebrating victory on mountain peak, {topic}",
                f"Scenic winding road leading through majestic landscape towards horizon, {topic}",
                f"Digital modern world with interconnected knowledge streams glowing, {topic}",
                f"Key unlocking glowing golden door of opportunity, {topic}",
                f"Growth concept with glowing seeds sprouting into magnificent tree, {topic}",
                f"Determined person stepping forward with confidence into bright future, {topic}",
                f"Epic sunset cinematic panorama celebrating triumph and knowledge, {topic}"
            ]
        else:
            title = f"The Shocking Secrets of {topic}"
            narrations = [
                f"Here is what nobody ever tells you about {topic} that will blow your mind!",
                f"Most people have been taught the complete opposite of what actually works.",
                f"Top researchers have revealed the exact method that guarantees massive breakthroughs.",
                f"Small, precise adjustments to your strategy create exponential long-term transformations.",
                f"Mastering this single skill will put you miles ahead of everyone else in 2026.",
                f"Put this into action right now and see the dramatic difference with your own eyes!",
                f"If you enjoyed this breakdown, hit that subscribe and follow button for daily secrets!"
            ]
            v_prompts = [
                f"Eye catching hook visual dramatic close-up of {topic}",
                f"Contrasting comparison visual showing myth vs reality of {topic}",
                f"Expert demonstrating the optimal effective technique of {topic}",
                f"Transformation before and after visual with vivid dynamic lighting, {topic}",
                f"Futuristic advantage visual showing high achievement related to {topic}",
                f"Inspiring person achieving great results and smiling with confidence, {topic}",
                f"Cinematic grand finale visual with golden lighting and subscribed icon, {topic}"
            ]

    scenes = _build_scenes(narrations, v_prompts, visual_style)
    return title, scenes


# ─────────────────────────────────────────────────────────────────────────────
# Master Script Generator Class
# ─────────────────────────────────────────────────────────────────────────────
class ScriptGenerator:
    """Intelligent topic-aware & multi-duration script generator."""

    @staticmethod
    def generate_from_topic(
        topic: str,
        language: str = "bn",
        target_duration: str = "reel",
        num_scenes: Optional[int] = None,
        visual_style: str = "cinematic"
    ) -> Dict[str, Any]:
        """
        Generates structured video scenes matching target duration & visual style.
        - "reel" / "short": 6-8 scenes (30-60 sec)
        - "long": 16-22 scenes (2-3 minutes)
        - "teaser": 3-4 scenes (15-25 sec)
        """
        is_long = target_duration in ("long", "full") or (num_scenes is not None and num_scenes >= 12)
        topic_lower = topic.lower()

        # 1. Detect Category
        if any(w in topic_lower for w in ["space", "মহাকাশ", "ব্ল্যাকহোল", "black hole", "গ্রহ", "নক্ষত্র", "galaxy", "universe", "মহাবিশ্ব", "cosmic", "quasars"]):
            title, scenes = _generate_space(topic, language, is_long, visual_style)
        elif any(w in topic_lower for w in ["ai", "এআই", "tech", "robot", "রোবট", "প্রযুক্তি", "computer", "কম্পিউটার", "software", "coding", "intelligence", "cyber"]):
            title, scenes = _generate_tech(topic, language, is_long, visual_style)
        else:
            title, scenes = _generate_generic_category(topic, "general", language, is_long, visual_style)

        # Slice to requested scene count if explicitly specified
        if num_scenes is not None and num_scenes > 0:
            scenes = scenes[:num_scenes]

        return {
            "title": title,
            "language": language,
            "target_duration": target_duration,
            "visual_style": visual_style,
            "num_scenes": len(scenes),
            "scenes": scenes
        }

    @staticmethod
    def parse_custom_script(
        raw_text: str,
        language: str = "en",
        visual_style: str = "cinematic"
    ) -> Dict[str, Any]:
        """
        Parses custom scripts of arbitrary length (supporting 1-minute, 3-minute, or 5-minute videos).
        Splits by line or sentence punctuation (both Bengali '।' and English '.', '?', '!').
        """
        # Split by non-empty lines first
        lines = [ln.strip() for ln in raw_text.split("\n") if ln.strip()]

        # If it was a single big paragraph, split by sentence endings
        if len(lines) == 1:
            raw = lines[0]
            # Split by Bengali DARI '।' or English '.', '?', '!'
            sentences = re.split(r'[।\.\?\!]+', raw)
            lines = [s.strip() for s in sentences if len(s.strip()) > 3]

        if not lines:
            lines = [raw_text.strip()]

        style_info = VISUAL_STYLES.get(visual_style, VISUAL_STYLES["cinematic"])
        style_booster = style_info.get("prompt_booster", "cinematic 8k masterpiece")

        scenes = []
        for i, line in enumerate(lines):
            # Clean prompt extracted from line content
            clean_sub = re.sub(r'[\r\n\t]+', ' ', line)[:90]
            scenes.append({
                "narration": line,
                "visual_prompt": f"Dramatic visual depicting: {clean_sub}, {style_booster}",
                "camera_motion": MOTIONS[i % len(MOTIONS)]
            })

        title = lines[0][:50] if lines else "Custom Video"

        return {
            "title": title,
            "language": language,
            "visual_style": visual_style,
            "num_scenes": len(scenes),
            "scenes": scenes
        }
