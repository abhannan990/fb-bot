"""The masked vlogger speaks for himself (Mission 01): Qwen3-TTS VoiceDesign (Apache 2.0) invents his voice from words. python voice.py KIND SEED OUT_DIR"""
import json, sys
from pathlib import Path

import librosa
import soundfile as sf
import torch
from faster_whisper import WhisperModel
from qwen_tts import Qwen3TTSModel

TEXTS = {
 "cn": "July sixth, two thousand nine. You are Cristiano Ronaldo. And today, you are the most expensive football player in history. Eighty million pounds. ... That's enough money to buy a small island. With a football pitch on it. ... Real Madrid wants to show you to the fans. ... Eighty thousand people fill the stadium. ... For a guy who hasn't kicked a single ball yet. ... Backstage, they hand you your shirt. You want number seven. ... Small problem. ... Number seven belongs to Raúl. The club legend. ... So you get... number nine. ... You walk out. Eighty thousand people scream your name. ... And your legs turn into spaghetti. ... Then someone throws you a ball. ... The whole stadium goes quiet. If you drop it... the whole world will see. ... One touch. Two. Ten. ... You flick it up... and catch it on your neck. ... And the stadium explodes. ... You kiss the badge. And you shout the Spanish you practised all night. ... That day, you were just the new guy. ... Nine years later, you leave as the club's greatest scorer of all time. Four hundred and fifty goals. ... And it all started... with one ball you couldn't drop.",
 "cv": "Number nine? ... Okay. Nine is good. ... Hala Madrid!",
 "ck": "Sorry, señor. Number seven is taken.",
 "cs": "Mom! He looked at me! He looked at me!",
 "qn": "What if today was your first day at Real Madrid? ... Yesterday, you were playing in your street, with a ball that had three holes in it. ... Today, a car picks you up. A real car. With seats. ... You walk into the stadium. ... Eighty thousand empty seats stare at you. ... In the locker room, there's a shirt with your name on it. ... Spelled wrong. ... And the captain's first words to you? ... You were holding the captain's banana. ... Training starts. The coach says: warm up. ... You warm up so hard, you pull a muscle. ... In the warm up. ... Then the coach passes you the ball. Your first touch at the biggest club in the world. ... It goes perfectly. ... Into the coach's face. ... Thirty players stare at you. ... This time, you don't think. You do what you did every day in your street. ... Left. Right. The little trick your grandma always laughed at. ... And the ball flies into the top corner. ... The captain drops his banana. ... And that's when you realize... day one isn't over. ... Because tonight... is your first real match.",
 "qh": "Is this... for me? ... That's... not how you spell my name. ... Sorry! Sorry, sorry! ... My street.",
 "qc": "Welcome, kid. ... First rule: nobody touches the captain's banana. ... Who taught you that?",
 "rk": "Kid. We haven't started yet. ... Again.",
 "mn": "Everyone at this school thinks you're just a normal student. ... But you've got a little secret. ... You're the boss of the most powerful mafia in the country. ... And right now? ... You just got bumped by a guy who wants YOU to say sorry. ... And you, the man who runs hundreds of men... ... Except your men saw everything. ... And clearly, they liked it a lot less than you did. ... Outside, six car doors open at the same time. ... You pick up your notebook with one hand... and with the other, you wave them back in.",
 "mb": "Hey! Watch where you're going! ... Uh... what are you doing with your hands?",
 "mm": "Sorry. ... Quick, quick, quick!",
 "hn": "What if your headphones let you hear everyone's thoughts... for exactly one minute? ... You press play. ... And the whole hallway gets loud. ... Okay. Cool. Funny. ... Then you hear your best friend, Leo. ... Moving away?! ... Forty seconds left. You look outside... and his dad is packing the car. ... Twenty seconds. You could pretend you heard nothing. ... Or... ... Five seconds. ... And just before the thoughts go quiet... you hear one more. ... Your teacher.",
 "hk": "I forgot my homework. Again.",
 "hg": "Does my hair look weird today?",
 "hl": "I can't tell him. I'm moving away tomorrow. ... Yeah! Totally fine! ... Not fine. Not fine at all. ... What? How?! ... Best friend ever.",
 "hm": "Leo... are you okay? ... I know you're leaving. ... Lucky guess. ... Then let's make today the best day ever. ... Not me.",
 "ht": "Who keeps eating my sandwiches?",
 "an": "Day one at a brand new school. ... You walk in... and the whole hallway goes silent. ... Nobody here knows your secret. ... Yet.",
 "ak": "Wait... is that him?",
 "ah": "Okay... why is everyone staring at me?",
 "rn": "You wake up. And something is very wrong. ... Your bed is the size of a swimming pool. And there's a giant gold statue of you, next to the bed. ... You look in the mirror. ... Perfect hair. Perfect teeth. Abs you did not earn. You are Cristiano Ronaldo. ... Your phone has six hundred million followers. And forty missed calls. ... Small problem. You have never played football in your life. ... The last time you kicked a ball, it landed on your own head. ... In the tunnel, eighty thousand fans are screaming your name. ... What thing? You panic. So you jump. You spin. And you shout the first word in your head. ... The stadium explodes. The match has not even started. ... Minute one. The ball comes to you. ... You run at it as fast as you can, and run straight past it. ... Minute eighty nine. Zero, zero. Penalty. ... Every single person looks at you. ... You place the ball. Three big steps back. Hands on hips. Exactly like on TV. ... You close your eyes, and kick. ... The ball hits the post. Then the keeper's head. Then the net. ... Goal. ... Eighty thousand people do the jump with you. ... That night, you fall asleep smiling. And then, you wake up. In your own tiny bed. ... Your phone buzzes. One new message. From Mom.",
 "rc": "Where are you?! The final starts in one hour!",
 "rm": "Boss. Do the thing. Like always.",
 "rh": "Siuuu!",
 "ro": "Why were you shouting Siuuu in your sleep?",
 "tn": "Everyone at school thinks you're just a normal kid. ... But you have one little secret. ... Snap your fingers, and time stops. For exactly ten seconds. ... And today, you're going to need it. ... Question one. You have no idea. ... Question two. Still no idea. ... Snap. ... The whole class freezes. A paper plane hangs in the air. The teacher is stuck in the middle of a sneeze. ... You walk to her desk. The answer sheet is right there. ... Seven seconds. ... You read the first answer. Then the second. Then the third. ... Two seconds. ... You sprint back, dive into your chair, and... ... time starts again. ... Ten minutes later, the teacher hands back the tests. ... Thirty heads turn to you. ... Snap. ... Everyone freezes. Except one person. ... Sami can move too.",
 "tt": "Surprise test! Phones away. Pens out. ... Achoo! ... Perfect score. Every single answer. ... Even the one I got wrong on my own sheet.",
 "ts": "Bro. Why are you breathing like that? ... You sat down two seconds ago. ... Okay. So what's the plan? ... What? You thought you were the only one?",
 "th": "Long walk.",
 "serious": ("I don't know my name. I don't know this room. I only know one thing. In sixty seconds... it kills me. "
   "And this mask... it won't come off. Like it grew on me. "
   "Last time? "
   "Six lines. Someone counted. Someone was here before me. Or... I was. "
   "Don't panic. Look. Think. "
   "The light... bounces off me. The mask is a mirror. They gave me the key... and locked it on my face. "
   "Six masks. Six men. And a photo of a man I don't remember being."),
 "keeper": ("Welcome back, Number Seven. Last time, you lasted four seconds. "
   "Good. Now you remember how to run."),
}
DESIGN = {
    "cn": "A friendly young man in his twenties telling a funny story to a friend, fast-paced and lively, with a sly smug smile in his voice, quick comic timing and light suspense on short lines. Natural everyday speech, clear, quick, not an announcer, not a documentary voice.",
    "cv": "A confident, cheerful young man of about twenty-four, a football star, slightly nervous then proud and joyful, shouting happily at the end. Natural speech.",
    "ck": "A polite, apologetic older kit man in his sixties with a soft, warm voice and a light Spanish accent.",
    "cs": "An overexcited little boy of about nine, shouting with joy, breathless and squeaky.",
    "qn": "A friendly young man in his twenties telling a funny story to a friend, fast-paced and lively, with a sly smug smile in his voice, quick comic timing and light suspense on short lines. Natural everyday speech, clear, quick, not an announcer, not a documentary voice.",
    "qh": "An excited, nervous teenage boy of about sixteen on his first day at a big football club. Amazed and shy, then embarrassed and quick, then quietly proud. Natural casual speech.",
    "qc": "A confident, warm football team captain, a man of about twenty-eight with a strong low voice. Friendly but serious about a silly rule, then truly amazed. Natural speech.",
    "rk": "A strict, gruff football coach in his fifties with a rough low voice. Dry, tired, deadpan, very short words.",
    "mn": "A friendly young man in his twenties telling a funny story to a friend, fast-paced and lively, with a sly smug smile in his voice, quick comic timing and light suspense on short lines. Natural everyday speech, clear, quick, not an announcer, not a documentary voice.",
    "mb": "A rude, cocky teenage boy of about sixteen, a school bully, shouting angrily in a hallway, then suddenly confused and a bit scared.",
    "mm": "A kind teenage boy of about thirteen. First a small calm polite apology, then a hurried urgent whisper. Natural casual speech.",
    "hn": "A friendly young man in his twenties telling a funny but touching story to a friend. Warm, lively, playful and quick, with a smile in his voice, light suspense on short lines and real feeling when it gets sad. Natural everyday speech, clear, not an announcer, not a documentary voice.",
    "hk": "A tired teenage boy of about thirteen grumbling to himself, flat and annoyed.",
    "hg": "A teenage girl of about thirteen worrying to herself, quick, a little dramatic.",
    "hl": "A cheerful teenage boy of about thirteen, the listener's best friend, hiding sad news. Quiet and sad when he thinks, fake-happy and too loud when he talks, then shocked, then warm and moved. Natural casual speech.",
    "hm": "A kind teenage boy of about thirteen talking to his best friend. Gentle and worried, then brave and warm, then a little cheeky and guilty at the end. Natural casual speech.",
    "ht": "A middle-aged male school teacher thinking to himself, grumpy, suspicious and very serious about his lunch.",
    "an": "A friendly young man in his twenties telling a funny story to a friend, fast-paced and lively, with a smile in his voice and light suspense on short lines. Natural everyday speech, clear, quick, not an announcer.",
    "ak": "A teenage girl of about fourteen whispering to her friend in a school hallway, shocked and curious, quick and breathy.",
    "ah": "A teenage boy of about fifteen, a little nervous and awkward, muttering to himself, then speaking up, half confused and half funny. Natural casual speech.",
    "rn": "A friendly young man in his twenties telling a funny story to a friend, fast and lively, with a dry sarcastic smile in his voice and quick comic timing. Natural everyday speech, clear, not an announcer, not a documentary voice.",
    "rc": "A stressed football coach in his fifties shouting into a phone, loud, panicked and furious, rough voice.",
    "rm": "A big football player in his twenties whispering excitedly to his team captain in a stadium tunnel, deep, eager and hyped.",
    "rh": "A young man doing a huge, joyful stadium celebration shout, long and loud, full of energy.",
    "ro": "A loving but tired mother in her forties, half annoyed and half amused, speaking calmly in the morning.",
    "tn": "A friendly young man in his twenties telling a funny story to a friend. Warm, lively, playful and quick, with a smile in his voice and light suspense on short lines. Natural everyday speech, clear, not an announcer, not a documentary voice.",
    "tt": "A strict middle-aged female school teacher with a sharp, loud classroom voice. Bossy and dramatic, then suspicious and amazed. Clear and expressive.",
    "ts": "A cheeky, laid-back teenage boy of about fifteen, the listener's best friend. Funny, relaxed, teasing and a little sly. Natural casual speech.",
    "th": "A nervous teenage boy of about fifteen, out of breath after running, trying to sound casual. Panting, short words.",
    "serious": "A man of about thirty with a deep, low, slightly rough baritone voice, alone and trapped, speaking his thoughts quietly to himself. Tense, scared but controlled, breathing between phrases, long pauses, a whisper at times, then cold determination. Cinematic and emotional, never funny, never a narrator, never an announcer.",
    "keeper": "An older man with a calm, smooth, very deep voice speaking through a prison loudspeaker. Polite, slow and quietly menacing, slightly amused, like he owns the place. Every word is calm and precise.",
    "hype": "A man of about thirty with a strong, low baritone voice, filming himself on a crazy challenge. Very energetic and excited like a top YouTube challenge creator, loud and punchy, quick reactions, funny pain, real panic, then a big happy shout. Baritone throughout, natural speech, not a narrator.",
    "dry": "A calm confident man of about thirty talking to his own camera during a dangerous stunt. Low, slightly husky voice, dry humour, relaxed at first and then truly alarmed. Natural vlogger speech with small pauses and quick bursts, not a narrator, not an announcer.",
    "deep": "A grown man of about thirty with a deep, low, masculine chest voice, filming his own adventure vlog. Lively and playful, fast everyday speech, joking with his viewers, grinning, then alarmed, then triumphant. His voice stays deep even when he is excited. Not a narrator, not an announcer.",
    "rogue": "A daring man of about thirty with a low, warm, slightly rough baritone voice, talking into his phone in the middle of a crazy mission. Energetic, quick, cheeky and funny, half whispering at times, bursting out when he gets excited. Baritone throughout, natural speech, not a narrator.",
}
kind, seed, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
torch.manual_seed(seed)
wavs, sr = model.generate_voice_design(text=TEXTS[kind], language="English", instruct=DESIGN[kind])
wav = out / f"{kind}_{seed}.wav"
sf.write(wav, wavs[0], sr)
audio = librosa.resample(wavs[0].astype('float32'), orig_sr=sr, target_sr=16000)
words = [w for s in WhisperModel("small.en", compute_type="int8").transcribe(audio, word_timestamps=True)[0] for w in s.words]
wav.with_suffix(".json").write_text(json.dumps([[w.word.strip(), round(w.start, 2), round(w.end, 2)] for w in words]))
print(kind, seed, f"{len(wavs[0]) / sr:.1f}s", " ".join(w.word.strip() for w in words))
