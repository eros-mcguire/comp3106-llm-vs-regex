"""LLM keyword parser (local, 4-bit quantised Qwen2.5-Instruct via llama.cpp).

Factors: model size (0.5B / 3B / 7B), prompting (zero-shot / 5-shot), output
control (free-form JSON / JSON-schema constrained decoding). Temperature 0,
fixed seed. Malformed output is NOT repaired: it counts as a failed parse
(the only clean-up is stripping surrounding whitespace and a ``` code fence).

Engine note: the proposal named Ollama. Ollama's binaries/registry were not
reachable from the experiment machine, so the same GGUF Q4_K_M model files are
run with llama-cpp-python, the llama.cpp engine Ollama itself wraps. Ollama's
"structured outputs" are implemented with llama.cpp's JSON-schema grammar, the
same mechanism used here (response_format with a schema).
"""
import json, os, time, re

INTENT_SLOTS = {
    "GetWeather": ["city", "state", "country", "geographic_poi", "current_location",
                   "spatial_relation", "timeRange", "condition_temperature",
                   "condition_description"],
    "BookRestaurant": ["restaurant_name", "restaurant_type", "cuisine", "served_dish", "sort",
                       "facility", "party_size_number", "party_size_description", "timeRange",
                       "city", "state", "country", "poi", "spatial_relation"],
    "AddToPlaylist": ["playlist", "playlist_owner", "artist", "entity_name", "music_item"],
}
ALL_SLOTS = sorted({s for v in INTENT_SLOTS.values() for s in v})
INTENTS = list(INTENT_SLOTS) + ["None"]

SYSTEM = """You are a parser for a voice assistant. Convert the user's utterance into one JSON object:
{"intent": <intent>, "slots": {<slot name>: <value>, ...}}

Allowed intents and their slots:
- GetWeather: city, state, country, geographic_poi, current_location, spatial_relation, timeRange, condition_temperature, condition_description
- BookRestaurant: restaurant_name, restaurant_type, cuisine, served_dish, sort, facility, party_size_number, party_size_description, timeRange, city, state, country, poi, spatial_relation
- AddToPlaylist: playlist, playlist_owner, artist, entity_name, music_item
- None: use this when the utterance is not one of the three intents above; slots must be {}.

Rules: copy every slot value exactly as it is written in the utterance (keep misspellings, abbreviations and numbers as written). Include only slots that are mentioned. Output only the JSON object, nothing else."""

# 5 dev-split examples (ids from data/dev.jsonl), chosen to cover all three intents
# and most slot types. Selected before the test sets were used.
FEWSHOT_IDS = None  # filled from data at load time: first matching by FEWSHOT_TEXT
FEWSHOT_TEXT = [
    "will it be warm in kipp rhode island one hour and 9 seconds from now",
    "will there be a storm on christmas day in my current place",
    "please book a table for 10 at a faraway top-rated brasserie in malaysia on oct the thirteenth",
    "add the artist todd snider to my electro latino playlist",
    "add welcome to the cruel world to my reggae classics",
]

MODELS = {
    "qwen0.5b": "qwen2.5-0.5b-instruct-q4_k_m.gguf (Qwen/Qwen2.5-0.5B-Instruct-GGUF)",
    "qwen3b": "qwen2.5-3b-instruct-q4_k_m.gguf (Qwen/Qwen2.5-3B-Instruct-GGUF)",
    "qwen7b": "Qwen2.5-7B-Instruct-Q4_K_M.gguf (bartowski/Qwen2.5-7B-Instruct-GGUF)",
}
MODEL_FILES = {"qwen0.5b": "q05.gguf", "qwen3b": "q3b.gguf", "qwen7b": "q7b.gguf"}


def schema():
    """Intent restricted to the enum; slots = string-valued object with free key order.

    A first version listed every slot name under "properties". llama.cpp's
    schema grammar emits listed properties in a fixed (here alphabetical) order,
    so after writing e.g. "playlist_owner" the model could no longer write
    "playlist" and pushed values into wrong slots (pilot run kept in
    results/pilot_ordered_schema). Slot names are therefore left to the prompt.
    """
    return {
        "type": "object",
        "properties": {
            "intent": {"type": "string", "enum": INTENTS},
            "slots": {"type": "object", "additionalProperties": {"type": "string"}},
        },
        "required": ["intent", "slots"],
    }


def load_fewshot(dev_path):
    dev = {json.loads(l)["text"]: json.loads(l) for l in open(dev_path, encoding="utf8")}
    shots = []
    for t in FEWSHOT_TEXT:
        ex = dev[t]
        shots.append((t, json.dumps({"intent": ex["intent"], "slots": {k: v for k, v in ex["slots"]}})))
    return shots


_LLM_CACHE = {}


class LLMParser:
    def __init__(self, model="qwen0.5b", shots=0, constrained=False, model_dir=None,
                 dev_path=None, n_threads=None, seed=3106):
        from llama_cpp import Llama
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_dir = model_dir or os.environ.get("MODEL_DIR", os.path.join(root, "..", "models"))
        path = os.path.join(model_dir, MODEL_FILES[model])
        key = (path,)
        if key not in _LLM_CACHE:
            _LLM_CACHE.clear()  # keep one model in RAM at a time
            _LLM_CACHE[key] = Llama(model_path=path, n_ctx=2048, n_threads=n_threads or os.cpu_count(),
                                    seed=seed, verbose=False)
        self.llm = _LLM_CACHE[key]
        self.model, self.shots, self.constrained, self.seed = model, shots, constrained, seed
        self.name = f"llm_{model}_{shots}shot_{'constrained' if constrained else 'free'}"
        self.messages = [{"role": "system", "content": SYSTEM}]
        if shots:
            for u, a in load_fewshot(dev_path or os.path.join(root, "data", "dev.jsonl"))[:shots]:
                self.messages += [{"role": "user", "content": u}, {"role": "assistant", "content": a}]
        self.last_tokens = 0
        self.last_raw = ""

    def parse(self, text):
        kw = dict(messages=self.messages + [{"role": "user", "content": text}],
                  temperature=0.0, top_k=1, seed=self.seed, max_tokens=160)
        if self.constrained:
            kw["response_format"] = {"type": "json_object", "schema": schema()}
        out = self.llm.create_chat_completion(**kw)
        raw = out["choices"][0]["message"]["content"] or ""
        u = out.get("usage", {})
        self.last_tokens = u.get("total_tokens", 0)
        self.last_prompt_tokens = u.get("prompt_tokens", 0)
        self.last_completion_tokens = u.get("completion_tokens", 0)
        self.last_raw = raw
        return self.decode(raw)

    @staticmethod
    def decode(raw):
        s = raw.strip()
        m = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", s, re.S)
        if m:
            s = m.group(1)
        try:
            obj = json.loads(s)
        except Exception:
            return {"intent": None, "slots": {}, "_invalid": True}
        if not isinstance(obj, dict) or obj.get("intent") not in INTENTS or not isinstance(obj.get("slots", {}), (dict, list)):
            return {"intent": None, "slots": {}, "_invalid": True}
        obj.setdefault("slots", {})
        if obj["intent"] == "None":
            obj["intent"] = None
        return obj
